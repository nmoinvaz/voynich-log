// Recherche d'une substitution homophonique : chaque symbole -> une lettre.
// Score = somme des log2 P(lettre | 4 précédentes) - lambda * N * KL(fréquences || langue).
// usage : solveur lm.bin train.txt test.txt graine balayages lambda
//   fichiers : entiers séparés par des blancs, -1 = coupure. Sortie JSON sur stdout.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <random>
#include <algorithm>
using namespace std;
const int A=22, K=5;
static vector<float> lp; static float uni[A];
static vector<int> lire(const char* f){ vector<int> v; FILE* h=fopen(f,"r"); if(!h){perror(f);exit(1);} int x; while(fscanf(h,"%d",&x)==1) v.push_back(x); fclose(h); return v; }
static double note(const vector<int>& c, const vector<int>& key, long& nwin){
  double s=0; nwin=0; int n=c.size();
  for(int j=0;j+K<=n;j++){ int code=0; bool ok=true; for(int t=0;t<K;t++){ int x=c[j+t]; if(x<0||x>=(int)key.size()||key[x]<0){ok=false;break;} code=code*A+key[x]; } if(ok){ s+=lp[code]; nwin++; } }
  return s; }
int main(int argc,char**argv){
  if(argc<7){fprintf(stderr,"usage\n");return 1;}
  FILE* h=fopen(argv[1],"rb"); if(!h){perror(argv[1]);return 1;}
  size_t NL=1; for(int i=0;i<K;i++) NL*=A; lp.resize(NL);
  if(fread(uni,sizeof(float),A,h)!=(size_t)A||fread(lp.data(),sizeof(float),NL,h)!=NL){fprintf(stderr,"lm\n");return 1;} fclose(h);
  vector<int> c=lire(argv[2]), te=lire(argv[3]);
  unsigned seed=atoi(argv[4]); int sweeps=atoi(argv[5]); double lambda=atof(argv[6]);
  int n=c.size(), ns=0; for(int x:c) ns=max(ns,x+1);
  vector<vector<int>> occ(ns), win(ns);
  vector<char> okw(n,0);
  for(int j=0;j+K<=n;j++){ bool ok=true; for(int t=0;t<K;t++) if(c[j+t]<0) ok=false; okw[j]=ok; }
  for(int i=0;i<n;i++) if(c[i]>=0) occ[c[i]].push_back(i);
  for(int s=0;s<ns;s++){ int last=-1; for(int i:occ[s]) for(int j=max(i-K+1,last+1);j<=i;j++){ if(j>=0&&j+K<=n&&okw[j]) win[s].push_back(j); last=max(last,j);} }
  long N=0; for(int s=0;s<ns;s++) N+=occ[s].size();
  mt19937 rng(seed); discrete_distribution<int> du(uni,uni+A); uniform_real_distribution<double> U(0,1);
  vector<int> key(ns), plain(n,-1); vector<double> cnt(A,0);
  for(int s=0;s<ns;s++){ key[s]=du(rng); cnt[key[s]]+=occ[s].size(); for(int i:occ[s]) plain[i]=key[s]; }
  auto pen=[&](double x,int l){ return x>0? x*log2(x/(N*uni[l])):0.0; };
  auto wsum=[&](int s){ double v=0; for(int j:win[s]){ int code=0; for(int t=0;t<K;t++) code=code*A+plain[j+t]; v+=lp[code]; } return v; };
  vector<int> ord(ns); for(int s=0;s<ns;s++) ord[s]=s;
  double T0= argc>7? atof(argv[7]):8.0, T1= argc>8? atof(argv[8]):0.3; vector<double> sc(A);
  vector<int> best=key; double bestv=-1e300;
  for(int it=0;it<sweeps;it++){
    double T= sweeps>1? T0*pow(T1/T0,(double)it/(sweeps-1)) : T1;
    if(it>=sweeps-3) T=1e-9;
    shuffle(ord.begin(),ord.end(),rng);
    for(int s:ord){ int a=key[s]; double m=occ[s].size(); if(m==0) continue;
      double mx=-1e300;
      for(int b=0;b<A;b++){ for(int i:occ[s]) plain[i]=b; double v=wsum(s);
        double p=0; if(b!=a) p=pen(cnt[a]-m,a)+pen(cnt[b]+m,b)-pen(cnt[a],a)-pen(cnt[b],b);
        sc[b]=v-lambda*p; mx=max(mx,sc[b]); }
      double z=0; for(int b=0;b<A;b++){ sc[b]=exp((sc[b]-mx)/T); z+=sc[b]; }
      double r=U(rng)*z; int b=0; for(;b<A-1;b++){ r-=sc[b]; if(r<=0) break; }
      key[s]=b; cnt[a]-=m; cnt[b]+=m; for(int i:occ[s]) plain[i]=b; }
  }
  long nw,nt; double tr=note(c,key,nw); double tv=note(te,key,nt);
  printf("{\"train_bits\":%.5f,\"train_fenetres\":%ld,\"test_bits\":%.5f,\"test_fenetres\":%ld,\"symboles\":%d,\"N\":%ld,\"cle\":[",-tr/max(1L,nw),nw,-tv/max(1L,nt),nt,ns,N);
  for(int s=0;s<ns;s++) printf("%d%s",key[s],s+1<ns?",":""); printf("]}\n");
  return 0; }
