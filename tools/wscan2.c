#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "rr_mem.h"
#include "rr_unity.h"
typedef struct { uint64_t lo, hi; } RCHUNK;
typedef struct {
    RCHUNK* chunks; int nchunks;
    volatile LONG next, stop;
    volatile LONG64 best_score, best_addr;
} WORLD_SCAN;
static int dict_ok(uint64_t d){ if(!PL(d)) return 0; uint64_t k=rr_u64(d); if(!PL(k)) return 0; char nm[64]={0}; if(!u_class_name(k,nm,sizeof(nm))) return 0; return strstr(nm,"Dictionary")!=NULL; }
static DWORD WINAPI wthread(LPVOID arg){
    WORLD_SCAN* s=(WORLD_SCAN*)arg;
    static __declspec(thread) uint8_t buf[0x10000];
    uint64_t kworld=0x1f7b2c58fb0ULL,kchar=0x1f7b2cba5d0ULL;
    long long reads=0, okreads=0, hits=0;
    for(;;){
        if(InterlockedCompareExchange(&s->stop,0,0)) break;
        LONG ci=InterlockedIncrement(&s->next)-1;
        if(ci>=s->nchunks) break;
        uint64_t a1=s->chunks[ci].hi;
        for(uint64_t a=s->chunks[ci].lo;a<a1;a+=sizeof(buf)){
            if(InterlockedCompareExchange(&s->stop,0,0)) break;
            size_t sz=(size_t)((a1-a)<sizeof(buf)?(a1-a):sizeof(buf));
            reads++;
            if(!rr_read(a,buf,sz)) continue;
            okreads++;
            for(size_t i=0;i+8<=sz;i+=8){
                uint64_t v; memcpy(&v,buf+i,8);
                if(v!=kworld) continue;
                hits++;
                uint64_t w=a+i; uint64_t dict=rr_u64(w+0x18);
                if(!dict_ok(dict)) continue;
                int n=0,stride=0,live=0,has_local=0; uint64_t ent=0;
                if(!u_dict(dict,&n,&ent,&stride)||n<0||n>4096||stride!=0x18) continue;
                for(int k=0;k<n;k++){ uint64_t obj=rr_u64(ent+(uint64_t)k*stride+0x10); if(!PL(obj)||rr_u64(obj)!=kchar) continue; live++; if(PL(rr_u64(obj+0x260))) has_local=1; }
                if(live<=0&&!has_local) continue;
                LONG64 score=((LONG64)has_local<<32)|(LONG64)live;
                printf("HIT w=%llx n=%d live=%d local=%d\n",(unsigned long long)w,n,live,has_local);
                if(has_local&&live>0){ InterlockedExchange64(&s->best_addr,(LONG64)w); InterlockedExchange64(&s->best_score,score); InterlockedExchange(&s->stop,1); break; }
                LONG64 cur=InterlockedCompareExchange64(&s->best_score,0,0);
                while(score>cur){ LONG64 prev=InterlockedCompareExchange64(&s->best_score,score,cur); if(prev==cur){ InterlockedExchange64(&s->best_addr,(LONG64)w); break; } cur=prev; }
            }
        }
    }
    (void)okreads;(void)hits;
    return 0;
}
int main(void){
    SetConsoleOutputCP(CP_UTF8);
    if(!rr_drv_open()){printf("open fail\n");return 1;}
    if(!rr_attach("ROB RUN.exe")){printf("no game\n");return 2;}
    struct REG { uint64_t base, size; }; static struct REG regs[32768]; int nr=0;
    uint64_t a=0x10000, hi=0x7FFFFFFFFFFFULL;
    while(a<hi&&nr<32768){ RR_REGION r; if(!rr_query_region(a,&r)){a+=0x10000;continue;} if(r.size==0) break; if(r.state==0x1000&&r.size>=0x1000&&(r.protect&0xEE)){ regs[nr].base=r.base; regs[nr].size=r.size; nr++; } uint64_t nx=r.base+r.size; if(nx<=a) break; a=nx; }
    printf("nreg=%d\n",nr);
    static RCHUNK chunks[1024]; int nch=0; const uint64_t step=16ULL<<20;
    for(int pass=0;pass<2;pass++){
        uint64_t minsz=pass==0?(8ULL<<20):0x1000; nch=0;
        for(int r=0;r<nr&&nch<1024;r++){
            if(regs[r].size<minsz) continue;
            if(pass==1&&regs[r].size>=(8ULL<<20)) continue;
            for(uint64_t x=regs[r].base;x<regs[r].base+regs[r].size&&nch<1024;x+=step) chunks[nch++]=(RCHUNK){x,(regs[r].base+regs[r].size-x)<step?regs[r].base+regs[r].size:x+step};
        }
        int covers=0; for(int c=0;c<nch;c++) if(chunks[c].lo<=0x1f9f1b0c000ULL&&chunks[c].hi>0x1f9f1b0c000ULL) covers=1;
        printf("pass=%d nch=%d covers_world=%d\n",pass,nch,covers);
        WORLD_SCAN s; memset(&s,0,sizeof(s)); s.chunks=chunks; s.nchunks=nch;
        DWORD t0=GetTickCount();
        HANDLE th[8]; for(int i=0;i<8;i++) th[i]=CreateThread(NULL,0,wthread,&s,0,NULL);
        WaitForMultipleObjects(8,th,TRUE,INFINITE); for(int i=0;i<8;i++) CloseHandle(th[i]);
        printf("pass=%d found=%llx ms=%lu\n",pass,(unsigned long long)s.best_addr,(unsigned long)(GetTickCount()-t0));
        if(s.best_addr) return 0;
    }
    return 3;
}
