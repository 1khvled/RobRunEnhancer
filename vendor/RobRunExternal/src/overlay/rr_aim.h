/* rr_aim.h - Target-region selection and bounded mouse-steering math. */
#ifndef RR_AIM_H
#define RR_AIM_H
#include "rr_game.h"
/* Profile IDs 0..6 retain their saved-setting meanings. Each full-rig area
 * chooses among real joints; ties use renderer order.
 */
enum { RR_AIM_HEAD, RR_AIM_NECK, RR_AIM_CHEST, RR_AIM_PELVIS,
       RR_AIM_CLOSEST, RR_AIM_ARMS, RR_AIM_LEGS, RR_AIM_FACE,
       RR_AIM_HANDS, RR_AIM_FEET, RR_AIM_GROUP_COUNT };
int rr_aim_bone_in_group(int group, int bone);
int rr_aim_point(const RR_PLAYER* player, int group, const RR_CAMERA* camera,
                 int width, int height, RR_V3* out);
/* When choosing among points, prefer the closest one whose ray is clear. */
int rr_aim_visible_point(const RR_PLAYER* player, int group, const RR_CAMERA* camera,
                         int width, int height, RR_V3* out, int (*clear)(RR_V3, RR_V3));

struct BR_Config;
typedef struct {
    const RR_PLAYER* player;
    RR_V3 point;
    float dx, dy;
} RR_AIM_PICK;

/* A held lock keeps priority on the original player. With aa_hard_lock only
 * the locked player is considered until the lock drops (dead, lost or no
 * visible joint). Otherwise with aa_smart_lock the lock sticks while the
 * target stays inside the FOV circle and only switches to a candidate more
 * than 3x closer to the crosshair; with it off only the locked player is
 * considered. */
RR_AIM_PICK rr_aim_pick(const RR_PLAYER* players, int count, const RR_CAMERA* camera,
                       int width, int height, const struct BR_Config* config,
                       uint64_t locked_addr, int32_t locked_id, int (*clear)(RR_V3, RR_V3));
/* 1 while the locked player is still in the roster and eligible (alive,
 * targetable, in range), regardless of line of sight or joint projection.
 * Used to hold the lock through transient LOS blocks instead of jumping to
 * another player near the crosshair. */
int rr_aim_lock_present(const RR_PLAYER* players, int count, const struct BR_Config* config,
                        uint64_t locked_addr, int32_t locked_id);
/* 1 when the locked player is in the roster and flagged dead: the lock ends
 * at once (no grace hold) so the next target can be acquired right away. */
int rr_aim_lock_dead(const RR_PLAYER* players, int count, uint64_t locked_addr,
                     int32_t locked_id);

typedef struct { float carry_x, carry_y; } RR_AIM_STEER;
/* Smooth state for velocity-based target leading. Keep one per aim worker. */
typedef struct {
    uint64_t addr;
    int32_t id;
    int group;
    RR_V3 position;
    float vx, vy, vz;      /* filtered 3D target velocity, m/s */
    float frame_ms;        /* smoothed snapshot interval */
    unsigned sample_at;
    int samples;
} RR_AIM_PREDICT;

/* Effective easing response for a projected error, in milliseconds. The
 * steering step eases faster close to the crosshair, and the prediction lead
 * uses the same value so the lead matches the gain actually applied. */
float rr_aim_response_ms(int smooth, float dx, float dy, float fov, int height);

/* Convert a fresh projected error into bounded mouse counts.
 * cal is 100 times the mouse counts per reference pixel at 1080p and 60-degree
 * vertical FOV. Measure it after changing game sensitivity.
 * A value of 100 assumes one mouse count per reference pixel.
 * hard_lock applies the full correction in one snapshot (no easing, no
 * near-target slow-down) so the crosshair snaps onto the locked joint. */
void rr_aim_step(RR_AIM_STEER* state, float dx, float dy, float fov, int height,
                 int smooth, int cal, unsigned elapsed_ms, int firing, int hard_lock,
                 int* mx, int* my);

void rr_aim_predict_reset(RR_AIM_PREDICT* predictor);
/* Feed the newest snapshot. Returns 1 and writes the led joint point when a
 * stable moving target is available. response_ms is the effective response
 * from rr_aim_response_ms (0 for hard lock); the lead covers the snapshot age
 * plus the residual easing lag at that gain, so tracking settles without the
 * per-frame lag sawtooth. Calling again with the same sample_at (dt == 0)
 * keeps the velocity filter and only advances the lead with age_ms, which
 * lets the steering loop re-project the same sample with a fresh camera. */
int rr_aim_predict(RR_AIM_PREDICT* predictor, uint64_t addr, int32_t id, int group,
                   RR_V3 point, RR_V3 position, unsigned sample_at, unsigned age_ms,
                   float response_ms, int enabled, RR_V3* out);

/* Target currently locked by aim assist (0 when none) for the ESP highlight. */
uint64_t rr_aim_locked_target(void);
#endif
