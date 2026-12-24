// Optional same-objective desktop comparison. Offline only.
#include "inputs/solver.hpp"
#include <iomanip>
__attribute__((noinline)) Answer solveOnce(int k, const Scene& s) {
    Problem p(s,bases[0],240);
    p.R=60;
    return p.solve(k);
}
int main() {
    Scene s{};s.w=2.4;s.g=40./240;s.m=1;s.obs[0]={.5,20./240};
    cout << "block,order,method,solves,us_per_solve,bend_x_cm,bend_y_cm,checksum\n" << setprecision(12);
    for(int block=0;block<=20;block++){
        for(int j=0;j<2;j++){
            int k=(block+j)%2?6:3;
            int reps=block?2000:200;
            Answer a;double sum=0;
            auto t=chrono::steady_clock::now();
            for (int i=0;i<reps;i++){
                a=solveOnce(k,s);
                sum+=a.p.x+2*a.p.y+a.length;
            }
            double elapsed=chrono::duration<double,micro>(chrono::steady_clock::now()-t).count();
            assert((a.p.x==109&&a.p.y==89)||(a.p.x==131&&a.p.y==-49));
            assert(abs(sum/reps-(a.p.x+2*a.p.y+a.length))<1e-6);
            if(block)cout<<block<<','<<j+1<<','<<methods[k]<<','<<reps<<','<<elapsed/reps<<','<<a.p.x<<','<<a.p.y<<','<<sum<<'\n';
        }
    }
}
