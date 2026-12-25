// Max-product CTC paths. Slot 10 is blank. Store the emitted prefix as an
// integer, since its length is known and every prefix fits in 64 bits.
#include <cstdint>
#include <algorithm>
struct Path {
    double score = -1e100;
    int64_t code = 0;
    void update(double s, int64_t c) {
        if (s > score) { score = s; code = c; }
    }
};
struct Layer { Path state[14][10][11]; };
extern "C" void decode(const double *logp, int frames, int64_t *out) {
    Layer a, b;
    Layer *prev=&a, *next=&b;
    prev->state[0][0][10].score=0;
    for(int t=0;t<frames;t++,logp+=11) {
        *next=Layer{};
        for(int n=0;n<=13;n++) for(int r=0;r<10;r++) {
            auto &src=prev->state[n][r];
            auto &dst=next->state[n][r];
            // Only the two highest scores are needed to exclude one label.
            int first=-1, second=-1;
            for(int j=0;j<=10;j++) {
                if(src[j].score < -1e90) continue;
                if(first<0 || src[j].score>src[first].score) {
                    second=first; first=j;
                } else if(second<0 || src[j].score>src[second].score) second=j;
                if(j<10) dst[j].update(src[j].score+logp[j],src[j].code);
            }
            if(first<0) continue;
            dst[10].update(src[first].score+logp[10],src[first].code);
            if(n==13) continue;
            for(int d=0;d<10;d++) {
                int k=first==d ? second : first;
                if(k<0) continue;
                int residue=(r+(n%2 ? 3 : 1)*d)%10;
                next->state[n+1][residue][d].update(src[k].score+logp[d],src[k].code*10+d);
            }
        }
        std::swap(prev,next);
    }
    Path best;
    for(int r=0;r<10;r++) {
        for(auto p:prev->state[13][r]) best.update(p.score,p.code);
        if(r==0) out[1]=best.code;
    }
    out[0]=best.code;
}
