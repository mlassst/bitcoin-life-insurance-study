# Le bitcoin à l'actif d'un assureur vie : note de synthèse

*Étude sur un assureur fictif, données publiques. Les chiffres sont produits par le code du
dépôt : `notebooks/analysis.ipynb`, graine 2026, 2 000 scénarios.*

## 1. Question et périmètre

Quelques investisseurs institutionnels se demandent s'il faut placer une petite part de
l'actif en bitcoin (BTC). Pour un assureur vie français, la question ne se limite pas au
rendement. Le rendement financier passe par la participation aux bénéfices avant
d'atteindre l'assuré. Le risque est mesuré par la formule standard de Solvabilité II, qui
ne prévoit aucun traitement explicite des crypto-actifs.

L'étude mesure l'effet d'une allocation de 0 à 5 % en BTC sur cinq grandeurs :

- le rendement financier ;
- le taux servi aux assurés ;
- le best estimate (BEL) ;
- le SCR marché ;
- le ratio de solvabilité.

**Assureur fictif :**

- actif de 1 100 M€ en valeur de marché, réparti à 85 % en obligations et 15 % en actions
  avant ajout du BTC ;
- provisions mathématiques de 1 000 M€ sur un contrat d'épargne en euros, avec un taux
  minimum garanti (TMG) de 0,5 % et une participation aux bénéfices ;
- PPB initiale nulle.

Le BTC est pris sur la poche obligataire.

## 2. Données et calibration

Toutes les données sont publiques :

- prix du BTC en dollars (Coinbase, via FRED), converti en euros, de décembre 2014 à
  novembre 2026 ;
- EURO STOXX 50 (BCE) depuis 1998 ;
- Euribor 3 mois (FRED/OCDE) depuis 1999 ;
- courbe des taux sans risque EIOPA en euros, sans correction pour volatilité, au
  30 novembre 2026.

**Taux (Vasicek).** Le modèle est dr = a(b − r)dt + σdW.

- La vitesse de retour a = 0,056 et la volatilité σ = 0,52 % sont estimées par une
  régression AR(1) sur l'Euribor. C'est la discrétisation exacte du processus.
- Le taux initial r₀ = 3,07 % et le niveau de long terme b = 3,60 % sont ensuite ajustés
  sur la courbe EIOPA. L'écart maximal est de 3,7 pb jusqu'à 30 ans.

La courbe initiale est donc reproduite, mais la volatilité reste historique et non
implicite.

**Actions.** Le modèle est un brownien géométrique de volatilité 19,6 %. La série de la BCE
est une moyenne mensuelle des clôtures, et la variance des écarts entre moyennes vaut les
deux tiers de celle du processus. L'estimation brute est donc corrigée d'un facteur √(3/2).

**BTC.** Le modèle est une diffusion de Merton à sauts, estimée par maximum de
vraisemblance sur 143 rendements mensuels. La volatilité de diffusion vaut 64 %. On compte
en moyenne 2,1 sauts par an, de taille moyenne −6,6 % (écart-type 10,2 %). La corrélation
avec les actions est de 0,15 sur 2015-2026.

**Rendements espérés en monde réel.** Ce sont des hypothèses, pas des estimations :

- 7,3 % pour les actions (drift historique des prix et 3 % de dividendes supposés) ;
- la même valeur pour le BTC.

La moyenne historique du BTC est de 66 % par an, avec une erreur-type de 19 %. Elle n'a
aucune valeur prédictive sur 30 ans.

**Contrôles du générateur.**

- En risque-neutre, l'espérance du déflateur redonne le prix zéro-coupon de Vasicek à
  moins de 0,4 % près jusqu'à 30 ans.
- Les prix actualisés des actions sont des martingales aux erreurs Monte-Carlo près.
- Pour le BTC, l'erreur-type de E[D·S] atteint 0,30 à 30 ans : avec une volatilité de
  64 %, la variance de S_T explose. Le modèle ALM rebalance chaque année et n'utilise que
  des rendements à un an, il n'est donc pas affecté.

## 3. Modèle actif-passif

La projection se fait au pas annuel sur 30 ans.

**Actif.**

- L'actif est rebalancé chaque année vers l'allocation cible.
- La poche obligataire est un fonds qui achète un zéro-coupon de maturité 8 ans et le
  revend au bout d'un an. Il est valorisé par la formule fermée de Vasicek.

**Participation aux bénéfices.**

- Le montant servi est le maximum de trois quantités :
  - le TMG ;
  - le minimum entre le taux concurrent et ce que permettent la PPB et 85 % des produits
    financiers positifs ;
  - la reprise d'un huitième de la PPB.
- Le taux concurrent est le taux zéro-coupon à 10 ans du scénario. Le reliquat est doté
  à la PPB, et l'insuffisance sous le TMG est à la charge de l'actionnaire.
- Les produits financiers négatifs sont reportés sur les exercices suivants, ce qui
  correspond au solde débiteur du compte de participation aux bénéfices. Un choc
  instantané à la date initiale entre par ce mécanisme. C'est lui qui donne à la
  participation future sa capacité d'absorption.

**Rachats.** Aux rachats structurels de 5 % s'ajoutent des rachats conjoncturels. Ils
suivent la fonction de l'ACPR (2013), avec des paramètres au milieu du corridor, appliquée
à l'écart entre taux servi et taux concurrent.

**BEL.** Il vaut E^Q[Σ D(t)·CF(t)], et les fonds propres valent l'actif moins le BEL, sans
marge de risque ni impôts. Un test de fuite vérifie que les flux actualisés et l'actif
final actualisé redonnent l'actif initial, à 0,5 % près dans les tests.

**SCR marché.** Chaque sous-module mesure la perte de fonds propres après un choc
instantané. Le BEL est recalculé avec les mêmes nombres aléatoires, donc la perte est
nette de l'absorption par la participation aux bénéfices.

- Taux : chocs du règlement délégué 2015/35 au point 10 ans (+42 % avec un minimum de
  1 point, −31 %), appliqués en translation parallèle.
- Actions de type 1 : choc de 39 %.
- BTC : traité comme une action de type 2, avec une corrélation de 0,75 avec le type 1.
  Trois hypothèses de choc sont comparées :
  - 49 %, celui des actions de type 2 ;
  - 69 %, la VaR historique à 99,5 % des rendements glissants sur 12 mois ;
  - 100 %, une perte totale.

Les risques de spread, d'immobilier, de change et de concentration ne sont pas modélisés,
pas plus que les SCR vie et opérationnel. Le ratio présenté rapporte les fonds propres au
seul SCR marché.

## 4. Résultats

| Part BTC | Rendement financier | Taux servi moyen | Taux servi, 5e centile | BEL | Fonds propres | Ratio, choc 49 % | Ratio, choc 69 % | Ratio, choc 100 % |
|---|---|---|---|---|---|---|---|---|
| 0 % | 4,02 % | 3,10 % | 2,30 % | 963,9 | 136,1 | 252 % | 252 % | 252 % |
| 1 % | 4,06 % | 3,11 % | 2,30 % | 964,6 | 135,4 | 248 % | 245 % | 240 % |
| 2 % | 4,10 % | 3,11 % | 2,23 % | 965,6 | 134,4 | 242 % | 236 % | 227 % |
| 3 % | 4,15 % | 3,10 % | 2,12 % | 966,6 | 133,4 | 235 % | 226 % | 212 % |
| 4 % | 4,19 % | 3,07 % | 1,88 % | 968,0 | 132,0 | 228 % | 215 % | 197 % |
| 5 % | 4,24 % | 3,04 % | 1,59 % | 969,5 | 130,5 | 219 % | 203 % | 181 % |

*Montants en M€. Le taux servi est moyenné sur 30 ans dans chaque scénario, et le
5e centile est pris sur les scénarios.*

**Rendement et taux servi.** Avec 5 % de BTC, le rendement financier moyen gagne
0,22 point, mais le taux servi moyen baisse légèrement, de 3,10 % à 3,04 %. Le gain ne
parvient pas à l'assuré, parce que la règle de participation est asymétrique :

- les bonnes années sont plafonnées par le taux concurrent, et le surplus est mis en
  réserve ;
- les mauvaises années ramènent le taux servi au TMG, et la perte est reportée sur les
  exercices suivants.

Le risque, lui, est transmis : le 5e centile du taux servi passe de 2,30 % à 1,59 %, et la
part des années servies au TMG double, de 6,1 % à 12,7 %.

**BEL et valeur temps des options.** Le BEL augmente de 5,6 M€, et les fonds propres
baissent d'autant. Le BEL équivalent certain, calculé avec des volatilités nulles, reste à
948,6 M€ quelle que soit la part de BTC. L'écart vient donc entièrement de la valeur temps
des options et garanties, qui passe de 15,3 à 20,9 M€. Placer en BTC augmente la valeur
des options données aux assurés (le TMG et l'asymétrie de la participation), et c'est
l'actionnaire qui en supporte le coût.

**SCR et ratio.** À 5 %, la perte brute sur le BTC vaut 27,0 M€ avec le choc à 49 %. La
perte nette n'est que de 15,0 M€ : la participation future absorbe environ 44 % du choc.
Avec les chocs de 69 % et de 100 %, les pertes nettes atteignent 21,3 et 31,2 M€. Le
SCR marché passe de 53,9 M€ à une valeur comprise entre 59,7 et 72,1 M€. Comme les fonds
propres baissent aussi, le ratio perd entre 34 et 71 points.

Le choix du choc pèse autant que la part allouée : à 5 %, l'écart entre l'hypothèse la
plus favorable et la plus prudente est de 38 points de ratio.

**Sensibilités à 5 % de BTC, choc de 69 %.**

| Cas | Taux servi moyen | Taux servi, 5e centile | Fonds propres | SCR marché | Ratio |
|---|---|---|---|---|---|
| Central | 3,04 % | 1,59 % | 130,5 | 64,3 | 203 % |
| Rendement espéré du BTC de 15 % | 3,29 % | 2,10 % | 130,5 | 64,3 | 203 % |
| Volatilité du BTC de 80 % | 2,96 % | 0,90 % | 128,1 | 64,1 | 200 % |
| Corrélation actions-BTC de 0,5 | 2,96 % | 0,98 % | 128,7 | 64,0 | 201 % |
| BTC pris sur les actions | 2,98 % | 1,78 % | 132,2 | 57,1 | 231 % |
| PPB initiale de 3 % des provisions | 3,16 % | 1,74 % | 111,6 | 61,2 | 182 % |
| TMG de 1,5 % | 3,25 % | 2,30 % | 114,8 | 71,3 | 161 % |
| Sans BTC (référence) | 3,10 % | 2,30 % | 136,1 | 53,9 | 252 % |

Trois lectures :

1. **Le rendement espéré du BTC ne change ni le BEL ni le SCR.** Ce sont des grandeurs
   risque-neutres. Seul un rendement espéré nettement supérieur à celui des actions rend
   le BTC favorable à l'assuré en moyenne.
2. **La volatilité et la corrélation avec les actions dégradent surtout la queue de
   distribution du taux servi.** Le 5e centile tombe à 0,90 % et à 0,98 %, alors que le
   ratio bouge peu.
3. **L'effet du BTC est du même ordre que celui d'autres paramètres du bilan.** Financer
   le BTC sur la poche actions limite la baisse du ratio, à 231 % au lieu de 203 %. Un
   TMG de 1,5 % coûte davantage que 5 % de BTC.

L'erreur Monte-Carlo est faible devant ces écarts : sur cinq autres graines, l'écart-type
du ratio est de 0,7 point.

## 5. Limites

- **Calibration des taux.** Vasicek est calé sur la courbe par r₀ et b seulement. Une
  calibration market-consistent demanderait des volatilités de swaptions, par exemple
  avec un Hull-White à un facteur.
- **Choc BTC.** La VaR à 99,5 % repose sur environ onze années indépendantes. Son
  intervalle de confiance est très large, d'où le choix de présenter trois hypothèses.
- **Dépendance.** Les sauts du BTC sont indépendants des actions. Une copule de Student ou
  des sauts communs captureraient les baisses simultanées, comme en mars 2020.
- **Comptabilité de l'actif.** Les obligations sont en valeur de marché et réalisées
  chaque année. Il n'y a ni coût amorti, ni réserve de capitalisation, ni provision pour
  risque d'exigibilité.
- **Change.** Le BTC est coté en dollars : une position non couverte supporterait un choc
  de change de 25 %, non inclus ici.
- **Périmètre du SCR.** Il est limité au marché. Le module vie (rachat massif), la marge de
  risque et les impôts différés modifieraient les niveaux de ratio. Le sens des écarts dus
  au BTC ne devrait pas en être changé, mais cela reste à vérifier.
- **Choix des chocs de taux.** Ce sont ceux du texte de 2015, alors que la revue de
  Solvabilité II modifie ce sous-module.

## 6. Conclusion et suite

Dans ce modèle, une allocation de quelques pour cent en BTC :

- augmente un peu le rendement moyen de l'actif ;
- n'augmente pas le taux servi moyen ;
- élargit la queue basse du taux servi ;
- augmente la valeur des garanties ;
- coûte entre 34 et 71 points de ratio de solvabilité marché à 5 %, selon le choc retenu.

Le choix du choc réglementaire est une question ouverte. Le modèle ne la tranche pas : il
en mesure l'enjeu.

L'article 132 de la directive 2009/138/CE (principe de la personne prudente) impose
qu'un assureur puisse identifier, mesurer, suivre et gérer les risques de ses placements.
Cette contrainte qualitative s'ajoute au calcul.

**Pistes pour le mémoire :**

- calibrer un Hull-White sur des volatilités implicites ;
- introduire une dépendance de queue entre BTC et actions ;
- modéliser la comptabilité en coût amorti et la réserve de capitalisation ;
- compléter le SCR (module vie, change, marge de risque) ;
- étudier une allocation dynamique, par exemple un plafond de BTC conditionné au ratio.
