/* rr_aim.c - Select target points and convert projected errors to mouse counts.
 * Selection uses snapshot data; the caller decides whether to send input.
 */
#include "rr_aim.h"
#include "rr_cham_anchors.h"
#include "rr_body_joints.h"
#include "menu_bridge.h"
#include <math.h>
#include <string.h>

static int aim_local_kind(const RR_PLAYER* players, int count) {
    for (int i = 0; i < count; ++i) {
        if (players[i].valid && players[i].local)
            return rr_role_kind(players[i].role);
    }
    return RR_ROLE_OTHER;
}

/* Shared target eligibility for acquisition and lock retention. Enemy-only
 * locks a local cop onto robbers and a local robber onto cops, so citizens,
 * hubbers and same-side players (clan/group friends and police coworkers) are
 * never targeted. With enemy-only off, the explicit team switches decide. */
static int aim_target_allowed(const RR_PLAYER* p, const BR_Config* config,
                              int local_kind) {
    if (!rr_relationship_allowed(p->relationships, config->aa_target_clan,
                                 config->aa_target_police))
        return 0;
    if (config->aa_enemy_only &&
        !rr_role_is_enemy(local_kind, rr_role_kind(p->role)))
        return 0;
    return 1;
}

RR_AIM_PICK rr_aim_pick(const RR_PLAYER* players, int count, const RR_CAMERA* camera,
                       int width, int height, const BR_Config* config,
                       uint64_t locked_addr, int32_t locked_id, int (*clear)(RR_V3, RR_V3)) {
    RR_AIM_PICK locked = {0}, best = {0};
    int local_kind = aim_local_kind(players, count);
    float locked_d2 = INFINITY, best_priority = INFINITY, best_d2 = INFINITY;
    float cx = width * 0.5f, cy = height * 0.5f;
    float radius = (float)(config->aa_fov_px > 0 ? config->aa_fov_px : 150);
    float limit = radius * radius;
    int group = config->aa_bone;
    /* Hard lock (and smart switching off) restrict the search to the
     * original player. The lock only counts while that player is still
     * present and eligible; otherwise candidates are considered again. */
    int lock_only = 0;
    if (locked_addr && (config->aa_hard_lock || !config->aa_smart_lock)) {
        for (int i = 0; i < count; ++i) {
            const RR_PLAYER* p = &players[i];
            if (p->addr != locked_addr || p->id != locked_id) continue;
            if (!p->valid || p->dead || p->is_vehicle || p->is_loot || p->local || p->hidden_in_object) continue;
            if (!aim_target_allowed(p, config, local_kind)) continue;
            if (!isfinite(p->dist) || (config->aa_dist > 0 && p->dist > (float)config->aa_dist)) continue;
            lock_only = 1;
            break;
        }
    }
    for (int i = 0; i < count; ++i) {
        const RR_PLAYER* p = &players[i];
        int is_locked = locked_addr && p->addr == locked_addr && p->id == locked_id;
        if (lock_only && !is_locked) continue;
        if (!p->addr || !p->valid || p->dead || p->is_vehicle || p->is_loot || p->local || p->hidden_in_object) continue;
        if (!aim_target_allowed(p, config, local_kind)) continue;
        if (!isfinite(p->dist) || (config->aa_dist > 0 && p->dist > (float)config->aa_dist)) continue;

        float sx, sy;
        RR_V3 point;
        if (!rr_aim_point(p, group, camera, width, height, &point) ||
            !game_w2s(camera, &point, width, height, &sx, &sy)) continue;
        float dx = sx - cx, dy = sy - cy;
        float d2 = dx*dx + dy*dy;
        /* The locked target keeps priority even when it drifts just outside
         * the acquisition circle; alternative targets must be inside it. */
        float max_d2 = is_locked ? INFINITY : limit;
        if (!isfinite(d2) || d2 > max_d2) continue;
        /* Keep acquisition outside the FOV cheap. If the nearest member is
         * blocked, search the same area for another visible joint. */
        if (clear && !clear(camera->pos, point)) {
            if (!rr_aim_visible_point(p, group, camera, width, height, &point, clear) ||
                !game_w2s(camera, &point, width, height, &sx, &sy)) continue;
            dx = sx - cx; dy = sy - cy; d2 = dx*dx + dy*dy;
            if (!isfinite(d2) || d2 > max_d2) continue;
        }
        if (is_locked) {
            locked = (RR_AIM_PICK){p, point, dx, dy};
            locked_d2 = d2;
            if (config->aa_hard_lock || !config->aa_smart_lock) break;
            continue;
        }
        float priority = config->aa_closest_first ? p->dist : d2;
        if (priority < best_priority || (priority == best_priority && d2 < best_d2)) {
            best = (RR_AIM_PICK){p, point, dx, dy};
            best_priority = priority;
            best_d2 = d2;
        }
    }
    if (locked.player) {
        if (config->aa_hard_lock || !config->aa_smart_lock) return locked;
        if (config->aa_smart_lock && best.player) {
            /* Sticky lock: stay on the locked player unless they left the
             * capture circle or another candidate is over three times closer
             * to the crosshair (squared distances, so 9x). */
            if (locked_d2 > limit || best_d2 * 9.0f < locked_d2)
                return best;
        }
        return locked;
    }
    return best;
}

int rr_aim_lock_present(const RR_PLAYER* players, int count, const BR_Config* config,
                        uint64_t locked_addr, int32_t locked_id) {
    if (!players || !config || !locked_addr) return 0;
    int local_kind = aim_local_kind(players, count);
    for (int i = 0; i < count; ++i) {
        const RR_PLAYER* p = &players[i];
        if (p->addr != locked_addr || p->id != locked_id) continue;
        if (!p->valid || p->dead || p->is_vehicle || p->is_loot || p->local ||
            p->hidden_in_object) return 0;
        if (!aim_target_allowed(p, config, local_kind)) return 0;
        if (!isfinite(p->dist) || (config->aa_dist > 0 && p->dist > (float)config->aa_dist))
            return 0;
        return 1;
    }
    return 0;
}

int rr_aim_lock_dead(const RR_PLAYER* players, int count, uint64_t locked_addr,
                     int32_t locked_id) {
    if (!players || !locked_addr) return 0;
    for (int i = 0; i < count; ++i) {
        const RR_PLAYER* p = &players[i];
        if (p->addr == locked_addr && p->id == locked_id) return p->dead ? 1 : 0;
    }
    return 0;
}

static float aim_response_base_ms(int smooth) {
    /* Snappy base ramp: 3.6 ms at smooth=1 up to 19.8 ms at smooth=10 before
     * the near/far dual-rate factor in rr_aim_response_ms speeds up close
     * corrections. */
    return 1.8f + 1.8f * fmaxf(1.0f, fminf(10.0f, (float)smooth));
}

float rr_aim_response_ms(int smooth, float dx, float dy, float fov, int height) {
    float response = aim_response_base_ms(smooth);
    if (isfinite(dx) && isfinite(dy) && fov > 10.0f && fov < 170.0f && height >= 16) {
        float scale = (1080.0f / (float)height) *
                      (tanf(fov * 3.14159265f / 360.0f) / 0.57735027f);
        float dist = hypotf(dx * scale, dy * scale);
        float near = 1.0f - fminf(1.0f, dist / 160.0f);
        response *= 0.42f + 0.58f * near;
    }
    return response;
}

void rr_aim_predict_reset(RR_AIM_PREDICT* predictor) {
    if (predictor) memset(predictor, 0, sizeof(*predictor));
}

int rr_aim_predict(RR_AIM_PREDICT* predictor, uint64_t addr, int32_t id, int group,
                   RR_V3 point, RR_V3 position, unsigned sample_at, unsigned age_ms,
                   float response_ms, int enabled, RR_V3* out) {
    if (!predictor || !out) return 0;
    int same = predictor->addr == addr && predictor->id == id && predictor->group == group;
    if (!enabled || !addr) {
        predictor->addr = 0; predictor->id = 0; predictor->group = 0;
        predictor->samples = 0; predictor->frame_ms = 0.0f;
        predictor->vx = predictor->vy = predictor->vz = 0;
        return 0;
    }
    if (!same) {
        predictor->addr = addr; predictor->id = id; predictor->group = group;
        predictor->position = position; predictor->sample_at = sample_at;
        predictor->vx = predictor->vy = predictor->vz = 0;
        predictor->frame_ms = 0.0f; predictor->samples = 0;
        return 0;
    }
    /* The steering loop may re-lead the same snapshot on several rendered
     * frames before the reader publishes a new one. dt == 0 means "same
     * target sample, fresh camera": keep the filtered velocity and only move
     * the lead forward with age_ms. A nonzero interval updates the filter. */
    unsigned dt = sample_at - predictor->sample_at;
    if (dt != 0) {
        if (dt > 120) {
            predictor->position = position; predictor->sample_at = sample_at;
            predictor->vx = predictor->vy = predictor->vz = 0;
            predictor->frame_ms = 0.0f; predictor->samples = 0;
            return 0;
        }
        if (dt < 4) {
            /* A genuinely new snapshot that arrived only a millisecond or two
             * after the previous one (a fast reader): track the position but
             * keep the filtered velocity, because a finite difference over
             * 1-3 ms is mostly noise. Resetting here would throw away the
             * lead every time the reader outpaces the 4 ms filter window. */
            predictor->position = position;
            predictor->sample_at = sample_at;
        } else {
            /* Track the snapshot cadence so the lead covers the time until the
             * next snapshot, which is what the next steering step will act on. */
            if (predictor->frame_ms <= 0.0f) predictor->frame_ms = (float)dt;
            else predictor->frame_ms += ((float)dt - predictor->frame_ms) * 0.25f;
            if (predictor->frame_ms < 4.0f) predictor->frame_ms = 4.0f;
            if (predictor->frame_ms > 100.0f) predictor->frame_ms = 100.0f;

            float inv = 1000.0f / (float)dt;
            float ivx = (position.x - predictor->position.x) * inv;
            float ivy = (position.y - predictor->position.y) * inv;
            float ivz = (position.z - predictor->position.z) * inv;
            predictor->position = position;
            predictor->sample_at = sample_at;
            if (!isfinite(ivx) || !isfinite(ivy) || !isfinite(ivz) ||
                !isfinite(position.x) || !isfinite(position.y) || !isfinite(position.z)) {
                predictor->vx = predictor->vy = predictor->vz = 0; predictor->samples = 0;
                return 0;
            }
            float inst_speed = sqrtf(ivx * ivx + ivy * ivy + ivz * ivz);
            if (inst_speed > 15.0f) {
                /* Teleport or rig reset: restart the velocity estimate; the next
                 * sample seeds the new position before any leading resumes. */
                predictor->addr = 0; predictor->id = 0; predictor->group = 0;
                predictor->vx = predictor->vy = predictor->vz = 0; predictor->samples = 0;
                return 0;
            }
            if (predictor->samples == 0) {
                predictor->vx = ivx; predictor->vy = ivy; predictor->vz = ivz;
                predictor->samples = 1;
            } else {
                /* Trust reversals faster than steady motion so juking targets do not
                 * overshoot; steady running gets smoother, less jittery leading. Scale
                 * the blend by snapshot interval so 30 Hz and 120 Hz sources converge
                 * in the same wall-clock time as 60 Hz. */
                float dot = predictor->vx * ivx + predictor->vy * ivy + predictor->vz * ivz;
                float alpha = dot < 0.0f ? 0.85f : 0.50f;
                float f = predictor->frame_ms > 4.0f ? predictor->frame_ms : 4.0f;
                if (f > 100.0f) f = 100.0f;
                alpha = 1.0f - powf(1.0f - alpha, f / 16.6667f);
                if (alpha > 0.92f) alpha = 0.92f;
                predictor->vx += (ivx - predictor->vx) * alpha;
                predictor->vy += (ivy - predictor->vy) * alpha;
                predictor->vz += (ivz - predictor->vz) * alpha;
                if (predictor->samples < 1000000) predictor->samples++;
            }
        }
    }
    float speed = sqrtf(predictor->vx * predictor->vx + predictor->vy * predictor->vy +
                        predictor->vz * predictor->vz);
    /* A slow reader can leave the target sample well over 50 ms old; the
     * camera loop is independent, so allow the lead to cover that age up to
     * a bounded window instead of dropping back to raw lagging points. */
    if (!isfinite(speed) || speed < 0.25f || speed > 13.0f || age_ms > 250) return 0;

    /* At steady state the post-step error is
     *   v * (lead - age_ms) - v * frame * (1 - g) / g
     * where g = 1 - exp(-step / response) is the easing gain rr_aim_step
     * applies (it clamps step to 24 ms). Leading by age_ms plus the residual
     * easing lag frame*(1-g)/g zeroes that error at any cadence, smoothing
     * level or target speed; with hard lock g is 1, so the lead is age_ms. */
    float frame = predictor->frame_ms;
    float step = frame < 24.0f ? frame : 24.0f;
    float resp = response_ms > 0.5f ? response_ms : 0.5f;
    if (resp > 250.0f) resp = 250.0f;
    float g = 1.0f - expf(-step / resp);
    if (g < 0.05f) g = 0.05f;
    float lag_ms = g < 0.9999f ? frame * (1.0f - g) / g : 0.0f;
    if (lag_ms > 90.0f) lag_ms = 90.0f;
    float lead_ms = (float)age_ms + lag_ms;
    if (lead_ms > 200.0f) lead_ms = 200.0f;
    float seconds = lead_ms * 0.001f;
    if (seconds > 0.65f / speed) seconds = 0.65f / speed;
    *out = (RR_V3){ point.x + predictor->vx * seconds,
                    point.y + predictor->vy * seconds,
                    point.z + predictor->vz * seconds };
    return 1;
}

/* Convert a fractional mouse step into whole counts, carrying the remainder
 * to the next sample so slow corrections still add up to the full error. */
static int aim_axis(float error, float gain, float limit, float* carry) {
    if (fabsf(error) < 0.25f) {
        *carry = 0.0f;
        return 0;
    }
    if (error * *carry < 0.0f) *carry = 0.0f;
    float step = fmaxf(-limit, fminf(limit, error * gain + *carry));
    int counts = (int)step;
    *carry = step - counts;
    return counts;
}

void rr_aim_step(RR_AIM_STEER* state, float dx, float dy, float fov, int height,
                 int smooth, int cal, unsigned elapsed_ms, int firing, int hard_lock,
                 int* mx, int* my) {
    *mx = *my = 0;
    if (!isfinite(dx) || !isfinite(dy) || !(fov > 10.0f && fov < 170.0f) || height < 16) {
        *state = (RR_AIM_STEER){0};
        return;
    }
    /* Project to the equivalent error at 1080p / 60 degrees. The same
     * angular error should produce the same correction at a different zoom. */
    float scale = (1080.0f / height) * (tanf(fov * 3.14159265f / 360.0f) / 0.57735027f);
    float rdx = dx * scale, rdy = dy * scale;
    /* Convert the normalized pixel error to mouse counts using cal. This
     * ratio depends on the game sensitivity; --aimtest measures it for the current
     * setup. A value of 100 assumes one count per reference pixel.
     */
    if (!(cal > 0)) cal = 100;
    float calib = (float)cal / 100.0f;
    if (hard_lock) {
        /* Hard lock: apply the whole correction in this snapshot. The limit
         * covers the entire 1080p-equivalent screen in one step so a target
         * anywhere in the FOV circle (or a held lock outside it) snaps
         * immediately. */
        float limit = 1000.0f * calib;
        *mx = aim_axis(rdx * calib, 1.0f, limit, &state->carry_x);
        *my = aim_axis(rdy * calib, 1.0f, limit, &state->carry_y);
        return;
    }
    /* Scale the per-step limit with calibration so it represents a similar
     * angular correction at different sensitivities.
     */
    float limit = fmaxf(24.0f, 180.0f * calib);
    float dt = (float)(elapsed_ms > 24 ? 24 : elapsed_ms);
    /* Dual-rate easing: snap quickly when the error is large, then ease off
     * near the joint so the crosshair settles without visible wobble. The
     * distance is measured after projection so zoom and resolution match. */
    float response = rr_aim_response_ms(smooth, dx, dy, fov, height);
    float gain = 1.0f - expf(-dt / response);
    float vertical_gain = 1.0f - expf(-dt / (response * (firing ? 0.8f : 1.0f)));
    *mx = aim_axis(rdx * calib, gain, limit, &state->carry_x);
    *my = aim_axis(rdy * calib, vertical_gain, limit, &state->carry_y);
}

int rr_aim_bone_in_group(int group, int bone) {
    if (bone<0 || bone>=RR_CHAM_BONES) return 0;
    switch (group) {
    case RR_AIM_HEAD: return bone>=RR_RIG_M_HEAD_1_JNT && bone<=RR_RIG_M_TONGUE_3_JNT;
    case RR_AIM_NECK: return bone==RR_RIG_M_NECK_JNT || bone==RR_RIG_L_ARM_0_JNT || bone==RR_RIG_R_ARM_0_JNT;
    case RR_AIM_CHEST: return bone==RR_RIG_M_SPINE_2_JNT || bone==RR_RIG_M_SPINE_3_JNT;
    case RR_AIM_PELVIS: return bone==RR_RIG_M_SPINE_1_JNT || bone==RR_RIG_L_LEG_1_JNT || bone==RR_RIG_R_LEG_1_JNT;
    case RR_AIM_ARMS: return (bone>=RR_RIG_L_ARM_0_JNT && bone<=RR_RIG_L_ARM_3_JNT) ||
                            (bone>=RR_RIG_R_ARM_0_JNT && bone<=RR_RIG_R_ARM_3_JNT) ||
                            bone==RR_RIG_L_ARMTWIST_JNT || bone==RR_RIG_R_ARMTWIST_JNT;
    case RR_AIM_LEGS: return (bone>=RR_RIG_L_LEG_1_JNT && bone<=RR_RIG_L_LEG_3_JNT) ||
                            (bone>=RR_RIG_R_LEG_1_JNT && bone<=RR_RIG_R_LEG_3_JNT);
    case RR_AIM_FACE: return bone>=RR_RIG_L_EYELIDUP_JNT && bone<=RR_RIG_M_TONGUE_3_JNT;
    case RR_AIM_HANDS: return (bone>=RR_RIG_L_ARM_3_JNT && bone<=RR_RIG_L_THUMB_3_JNT) ||
                             (bone>=RR_RIG_R_ARM_3_JNT && bone<=RR_RIG_R_THUMB_3_JNT);
    case RR_AIM_FEET: return (bone>=RR_RIG_L_LEG_3_JNT && bone<=RR_RIG_L_FOOT_2_JNT) ||
                            (bone>=RR_RIG_R_LEG_3_JNT && bone<=RR_RIG_R_FOOT_2_JNT);
    case RR_AIM_CLOSEST: return rr_rig_is_body_joint(bone);
    default: return 0;
    }
}

static int full_rig_point(const RR_PLAYER* p, int group, const RR_CAMERA* cam,
                          int width, int height, RR_V3* out, int (*clear)(RR_V3, RR_V3)) {
    if (!cam || !cam->valid || width<1 || height<1 || p->nbones!=RR_CHAM_BONES) return 0;
    int found=0; float best=INFINITY;
    for (int bone=0;bone<RR_CHAM_BONES;++bone) {
        if (!rr_aim_bone_in_group(group,bone)) continue;
        RR_V3 point={p->bone[bone][0],p->bone[bone][1],p->bone[bone][2]};
        float dx=point.x-p->pos.x,dy=point.y-p->pos.y,dz=point.z-p->pos.z,x,y;
        if (!isfinite(dx) || !isfinite(dy) || !isfinite(dz) || dx*dx+dy*dy+dz*dz>36.0f ||
            !game_w2s(cam,&point,width,height,&x,&y) || !isfinite(x) || !isfinite(y)) continue;
        float sx=x-width*.5f,sy=y-height*.5f,score=sx*sx+sy*sy;
        if (score>=best || !isfinite(score) || (clear && !clear(cam->pos,point))) continue;
        *out=point; best=score; found=1;
    }
    return found;
}

static int mesh_anchor(const RR_PLAYER* p, int index, RR_V3* out) {
    if (!p->cham_valid || index<0 || index>=12) return 0;
    const RR_CHAM_ANCHOR* a=&rr_cham_anchors[index];
    const float* m=p->cham_skin[a->bone];
    out->x=m[0]*a->p[0]+m[1]*a->p[1]+m[2]*a->p[2]+m[3];
    out->y=m[4]*a->p[0]+m[5]*a->p[1]+m[6]*a->p[2]+m[7];
    out->z=m[8]*a->p[0]+m[9]*a->p[1]+m[10]*a->p[2]+m[11];
    float dx=out->x-p->pos.x,dy=out->y-p->pos.y,dz=out->z-p->pos.z;
    return isfinite(dx) && isfinite(dy) && isfinite(dz) && dx*dx+dy*dy+dz*dz<36.0f;
}

static RR_V3 group_point(const RR_PLAYER* p, int group) {
    RR_V3 joint;
    if (mesh_anchor(p,group,&joint)) return joint;
    int idx = p->bone_group[group];
    if (p->nbones > 0 && p->nbones <= RR_MAX_BONES && idx >= 0 && idx < p->nbones) {
        RR_V3 v = { p->bone[idx][0], p->bone[idx][1], p->bone[idx][2] };
        return v;
    }
    /* When the game has not created the skeleton, estimate from the character
     * origin. These are position estimates, not measured bone transforms. */
    static const float standing[4] = { 1.65f, 1.48f, 1.20f, 0.88f };
    static const float crouched[4] = { 1.00f, 0.90f, 0.72f, 0.48f };
    RR_V3 v = p->pos;
    v.y += p->crouch == 1 ? crouched[group] : standing[group];
    return v;
}

static int limb_point(const RR_PLAYER* p, int group, const RR_CAMERA* cam, int width, int height,
                      RR_V3* out, int (*clear)(RR_V3, RR_V3)) {
    int start=group==5?4:8,found=0; float best=0;
    for (int side=0;side<2;++side) {
        RR_V3 a,b; float x,y;
        if (!mesh_anchor(p,start+side*2,&a) || !mesh_anchor(p,start+side*2+1,&b)) continue;
        RR_V3 mid={(a.x+b.x)*0.5f,(a.y+b.y)*0.5f,(a.z+b.z)*0.5f};
        if (!game_w2s(cam,&mid,width,height,&x,&y)) continue;
        float dx=x-width*0.5f,dy=y-height*0.5f,dist=dx*dx+dy*dy;
        if ((!found || dist<best) && (!clear || clear(cam->pos,mid))) {
            *out=mid;best=dist;found=1;
        }
    }
    return found;
}

int rr_aim_visible_point(const RR_PLAYER* p, int group, const RR_CAMERA* cam,
                         int width, int height, RR_V3* out, int (*clear)(RR_V3, RR_V3)) {
    if (!p || !out || (clear && !cam)) return 0;
    if (group < 0 || group >= RR_AIM_GROUP_COUNT) group = RR_AIM_HEAD;
    if (p->full_rig) return full_rig_point(p,group,cam,width,height,out,clear);
    if (group>=RR_AIM_FACE) return 0;
    if (group>=5) return limb_point(p,group,cam,width,height,out,clear);
    if (group != 4) {
        *out = group_point(p, group);
        return !clear || clear(cam->pos,*out);
    }
    int found = 0; float best = 0;
    for (int i = 0; i < 6; ++i) {
        RR_V3 point; float x, y;
        if (i<4) point=group_point(p,i);
        else if (!limb_point(p,i+1,cam,width,height,&point,clear)) continue;
        if (!game_w2s(cam, &point, width, height, &x, &y)) continue;
        float dx = x - width * 0.5f, dy = y - height * 0.5f;
        float d = dx*dx + dy*dy;
        if ((!found || d < best) && (i >= 4 || !clear || clear(cam->pos,point))) {
            *out = point; best = d; found = 1;
        }
    }
    return found;
}

int rr_aim_point(const RR_PLAYER* p, int group, const RR_CAMERA* cam,
                 int width, int height, RR_V3* out) {
    return rr_aim_visible_point(p,group,cam,width,height,out,0);
}
