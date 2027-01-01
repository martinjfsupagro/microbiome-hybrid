# 77-effet_bassin.R -- effet du bassin versant, ressemblance Avignon / Saint-Just, tests de categorie station par station
# (retour d'Andre du 2027-01-01 ; integration decidee par JF le meme jour). Analyse EXPLORATOIRE : proposee apres lecture de
# l'article complet ; regles ecrites dans cet en-tete avant le calcul, mais non commitees avant lui (premier passage le
# 2027-01-01 depuis /scratch, memes code et graines ; ce script refait le calcul depuis le depot).
# Sorties : results/effet_bassin/{bassin,distances_stations,categorie_par_station,dispersion_par_station}.tsv
# Rscript de ~/bin/envs/dada2 (vegan 2.7.5). Lancer depuis la racine du depot.
# Exploration demandee par Andre (retour du 2027-01-01) : effet bassin, Avignon ~ Saint-Just, tests station par station,
# contraste alpha externe/interne par station et bassin. Regles fixees avant calcul.
#  - memes echantillons que scripts/20 et 66 (matrices N400 a 3000 lectures, join dada2_id) ; 4 metriques x 3 runs x 4 tissus.
#  - bassins : Ain = Chavannes, Pont-d'Ain ; Ardeche = Rosieres, Saint-Just ; Durance = les 5 autres.
#  A. BASSIN : l'unite repliquee est la STATION. Pseudo-F = (SS bassin/2)/(SS station dans bassin/6), pondere par individus ;
#     p = enumeration de toutes les attributions distinctes des 9 stations a des groupes 2/2/5. Idem Pt seuls.
#     Version non ponderee : T = distance^2 moyenne inter-bassins - intra-bassin entre centroides (corrigee du bruit d'echantillonnage).
#     Variante posterieure aux donnees (hypothese d'Andre) : Avignon range avec l'Ardeche ("axe Rhone").
#  B. AVIGNON/SAINT-JUST : distance^2 entre centroides corrigee (moy inter - demi-moyennes intra), rang parmi les 36 paires et parmi
#     les 8 voisins d'Avignon ; puis station x annee, et Cn seuls.
#  C. STATION PAR STATION : D ~ campagne + categorie, permutations dans campagne ; categories avec >= 3 echantillons, passes 1 et 2 ;
#     dispersion (betadisper bias.adjust) dans une seule campagne (Avignon et Buech : 2015).
#  D. ALPHA (externe / interne par bassin) : scripts/78.
suppressPackageStartupMessages(library(vegan)); options(width=200)
P <- "."; OUT <- "results/effet_bassin"; dir.create(OUT, FALSE, TRUE)
MD0 <- read.csv(file.path(P,"metadata/analysis_metadata.csv"), stringsAsFactors=FALSE, colClasses=c(annee="character")); rownames(MD0) <- MD0$dada2_id
sh <- c("Avignon"="Avignon","Canal (usine du Largue)"="Largue","Chavannes-sur-Suran"="Chavannes","Confluence Buech-Meouge"="Buech","Manosque-Oraison"="Manosque","Pertuis"="Pertuis","Pont-d'Ain"="PontdAin","Rosieres"="Rosieres","Saint-Just-d'Ardeche"="SaintJust")
MD0$st <- unname(sh[MD0$station]); stopifnot(!anyNA(MD0$st))
BAS <- c(Chavannes="Ain",PontdAin="Ain",Rosieres="Ardeche",SaintJust="Ardeche",Avignon="Durance",Largue="Durance",Buech="Durance",Manosque="Durance",Pertuis="Durance")
num <- suppressWarnings(as.integer(MD0$individual)); MD0$sty <- paste0(MD0$st,"_",MD0$annee); MD0$blk <- MD0$sty
pp <- MD0$st=="Pertuis"; MD0$blk[pp] <- ifelse(num[pp]<=1014,"Pertuis_a","Pertuis_b")
p1 <- as.character(MD0$inclus_passe1) %in% c("True","TRUE")
TIS <- c("caudale","branchie","midgut","hindgut"); RUN <- paste0("durance",1:3)
ssw <- function(D2,g) sum(tapply(seq_along(g),g,function(i) sum(D2[i,i])/(2*length(i))))
cen <- function(D2,g){ u<-sort(unique(g)); w<-sapply(u,function(a){i<-g==a;n<-sum(i); sum(D2[i,i])/(n*(n-1))})
  m<-outer(seq_along(u),seq_along(u),Vectorize(function(a,b) if(a==b) 0 else mean(D2[g==u[a],g==u[b]])-w[a]/2-w[b]/2)); dimnames(m)<-list(u,u); m }
assigns <- function(sizes,n){ # etiquetages distincts a permutation pres des groupes de meme taille
  rec <- function(lab,k){ if(k>length(sizes)) return(list(lab)); fr<-which(lab==0); o<-list()
    for(cc in combn(length(fr),sizes[k],simplify=FALSE)){ s<-fr[cc]; if(k>1 && sizes[k]==sizes[k-1] && min(s)<min(which(lab==k-1))) next
      l<-lab; l[s]<-k; o<-c(o,rec(l,k+1)) }; o }
  do.call(rbind,rec(integer(n),1)) }
btest <- function(D2,g,bas){ u<-sort(unique(g)); b<-bas[u]; n<-length(g); sst<-sum(D2)/(2*n); sws<-ssw(D2,g); sb<-length(unique(b))
  Fb<-function(lab){ w<-ssw(D2,lab[match(g,u)]); ((sst-w)/(sb-1))/((w-sws)/(length(u)-sb)) }
  sz<-sort(table(b)); A<-assigns(as.integer(sz),length(u)); Fo<-Fb(as.character(b)); Fp<-apply(A,1,function(x) Fb(x))
  C<-cen(D2,g); Tt<-function(lab){ s<-outer(lab,lab,"=="); k<-upper.tri(C); mean(C[k&!s])-mean(C[k&s]) }
  To<-Tt(as.character(b)); Tp<-apply(A,1,Tt); w<-ssw(D2,as.character(b)[match(g,u)])
  Rp <- apply(A,1,function(x) 1-ssw(D2,x[match(g,u)])/sst)
  data.frame(n=n,n_st=length(u),n_attr=nrow(A),R2_bassin=1-w/sst,R2_attendu=mean(Rp),R2_station_dans_bassin=(w-sws)/sst,R2_station_total=1-sws/sst,F=Fo,p_F=mean(Fp>=Fo-1e-9),T=To,p_T=mean(Tp>=To-1e-12)) }
fl <- Sys.glob(file.path(P,"results/rarefaction/beta_mean_*_N400.rds")); stopifnot(length(fl)==4)
A<-list();B<-list();C<-list();DI<-list(); BAS2<-replace(BAS,"Avignon","Ardeche")
for(f in fl){ met<-sub("^beta_mean_(.*)_N[0-9]+\\.rds$","\\1",basename(f)); M<-as.matrix(readRDS(f)); lab<-rownames(M)[rownames(M)%in%MD0$dada2_id]
 for(r in RUN) for(t in TIS){ ids<-lab[MD0[lab,"run_label"]==r & MD0[lab,"tissue"]==t]; md<-MD0[ids,]
  key<-data.frame(metrique=met,run=r,tissu=t)
  doB<-function(k,ens,bas,nom){ g<-md$st[k]; ok<-g%in%names(which(table(g)>=3)); i<-which(k)[ok]; A[[length(A)+1]]<<-cbind(key,ens=ens,groupe=nom,btest(M[ids[i],ids[i]]^2,md$st[i],bas)) }
  al<-rep(TRUE,length(ids)); doB(al,"tous",BAS,"3 bassins"); doB(al,"tous",BAS2,"Avignon avec Ardeche"); doB(md$categorie=="Pt","Pt",BAS,"3 bassins")
  doD<-function(k,ens,col){ g<-md[[col]][k]; ok<-g%in%names(which(table(g)>=3)); i<-which(k)[ok]; x<-cen(M[ids[i],ids[i]]^2,md[[col]][i]); w<-which(upper.tri(x),arr.ind=TRUE)
    B[[length(B)+1]]<<-cbind(key,ens=ens,niveau=col,g1=rownames(x)[w[,1]],g2=colnames(x)[w[,2]],d2=x[w],row.names=NULL) }
  doD(al,"tous","st"); doD(al,"tous","sty"); doD(md$categorie=="Cn","Cn","st"); doD(md$categorie=="Cn","Cn","sty")
  for(ps in 1:2) for(s in unique(md$st)){ k0<-md$st==s & (ps==2 | p1[match(ids,MD0$dada2_id)])
   for(ct in c("Cn-Hy-Pt","Cn-Hy","Hy-Pt","Cn-Pt")){ if(ct=="Cn-Pt" && ps==1) next
    cs<-strsplit(ct,"-")[[1]]; k<-k0 & md$categorie%in%cs; if(s=="Avignon") k<-k & md$annee=="2015"
    tb<-table(factor(md$categorie[k],cs)); if(any(tb<3)) next
    m<-md[k,]; m$cat<-factor(m$categorie); m$blk<-factor(m$blk); D<-as.dist(M[ids[k],ids[k]]); set.seed(20270101)
    fo<-if(nlevels(m$blk)>1) D~blk+cat else D~cat
    a<-adonis2(fo,data=m,permutations=how(nperm=999,blocks=m$blk),by="terms")
    C[[length(C)+1]]<-cbind(key,passe=ps,station=s,contraste=ct,n=paste(tb,collapse="/"),R2=a["cat","R2"],df=a["cat","Df"],ntot=nrow(m),p=a["cat","Pr(>F)"])
    if(ct %in% c("Cn-Hy-Pt") || (s%in%c("Avignon","Manosque","Rosieres"))){ kk<-k; if(s=="Buech") kk<-k & md$annee=="2015"; tb2<-table(factor(md$categorie[kk],cs)); if(all(tb2>=3)){
      b<-betadisper(as.dist(M[ids[kk],ids[kk]]),factor(md$categorie[kk]),type="median",bias.adjust=TRUE); set.seed(20270101); pt<-permutest(b,permutations=999)
      dm<-tapply(b$distances,b$group,median); DI[[length(DI)+1]]<-cbind(key,passe=ps,station=s,n=paste(tb2,collapse="/"),Cn=unname(dm["Cn"]),Hy=unname(dm["Hy"]),Pt=unname(dm["Pt"]),p=pt$tab[1,"Pr(>F)"]) }}
   }}
 }; cat(met,"ok\n") }
wr<-function(x,n){x<-do.call(rbind,x);write.table(x,file.path(OUT,n),sep="\t",quote=FALSE,row.names=FALSE);x}
A<-wr(A,"bassin.tsv");B<-wr(B,"distances_stations.tsv");C<-wr(C,"categorie_par_station.tsv");DI<-wr(DI,"dispersion_par_station.tsv")
cat("FIN\n")
