/* Textures de bois calculées EN VOLUME pour le manche de nomi (forme Ouchi).
 *
 * Lignes, vaisseaux et rayons sont des fonctions de (x, y, z). Chaque image est une coupe ou un déroulé de ce volume :
 * le dessin se poursuit donc d'une face à l'autre, comme dans un vrai morceau de bois.
 * x = axe du manche (sens du fil), y et z = section, en millimètres.
 *
 *   gcc -O3 -march=native -ffast-math -fopenmp bois_volume.c -lm -o bois_volume
 *   bois_volume essence chene.bin fil   profil.txt     L H sortie.ppm [suréch.]    déroulé d'une surface tournée
 *   bois_volume essence chene.bin carre profil.txt     L H sortie.ppm [suréch.]    déroulé d'un conduit carré (logement de la soie)
 *   bois_volume essence chene.bin coupe x,côté[,y0,z0] L H sortie.ppm [suréch.]    coupe en travers
 *     essence    1 = tagayasan (cassia du Siam, 鉄刀木), 2 = chêne clair
 *     chene.bin  tirages aléatoires du chêne de Manche_Chene_Octogonal
 *     profil.txt lignes « x r », x croissant ; bas de l'image = premier x */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define PI 3.14159265f
#define TAU 6.2831853f
typedef struct { float r, g, b; } C3;

static inline float cl(float a, float b, float v) { return v < a ? a : v > b ? b : v; }
static inline float lis(float a, float b, float v) { float u = cl(0, 1, (v - a) / (b - a)); return u * u * (3 - 2 * u); }
static inline C3 mix(C3 a, C3 b, float k) { C3 c = { a.r + (b.r - a.r) * k, a.g + (b.g - a.g) * k, a.b + (b.b - a.b) * k }; return c; }
static inline C3 mul(C3 a, float k) { C3 c = { a.r * k, a.g * k, a.b * k }; return c; }

/* ---------------------------------------------------------------- hasard et bruit */
static inline uint32_t h3(int x, int y, int z) {
    uint32_t h = (uint32_t)x * 0x8da6b343u ^ (uint32_t)y * 0xd8163841u ^ (uint32_t)z * 0xcb1ab31fu;
    h ^= h >> 15; h *= 0x2c1b3c6du; h ^= h >> 12; h *= 0x297a2d39u; return h ^ (h >> 15); }
static inline float u01(uint32_t h) { return (h & 0xffffff) / 16777216.f; }
static inline float tir(uint32_t *h) { uint32_t v = *h | 1u; v ^= v << 13; v ^= v >> 17; v ^= v << 5; *h = v; return u01((v * 0x9E3779B1u) >> 7); }
static inline float gr(int i, int j, int k, float x, float y, float z) {
    uint32_t h = h3(i, j, k) & 15; float u = h < 8 ? x : y, v = h < 4 ? y : (h == 12 || h == 14) ? x : z;
    return ((h & 1) ? -u : u) + ((h & 2) ? -v : v); }
/* bruit de gradient 3D d'écart-type 1 */
static float n1(float x, float y, float z) {
    int i = (int)floorf(x), j = (int)floorf(y), k = (int)floorf(z); x -= i; y -= j; z -= k;
    float a = x * x * x * (x * (x * 6 - 15) + 10), b = y * y * y * (y * (y * 6 - 15) + 10), c = z * z * z * (z * (z * 6 - 15) + 10);
#define G(p, q, r) gr(i + p, j + q, k + r, x - p, y - q, z - r)
#define LP(t, a, b) ((a) + (t) * ((b) - (a)))
    return 3.7f * LP(c, LP(b, LP(a, G(0,0,0), G(1,0,0)), LP(a, G(0,1,0), G(1,1,0))),
                        LP(b, LP(a, G(0,0,1), G(1,0,1)), LP(a, G(0,1,1), G(1,1,1)))); }
/* rayons fins : feuilles radiales d'une ou deux cellules, hautes de quelques dixièmes ; renvoie 0..1 */
static float rayonnets(float x, float t, float rho, float pas, float haut, float ep) {
    float r = 0; t += .22f * pas * n1(x / 5, t / (3 * pas), rho / 1.9f); int i0 = (int)floorf(t / pas);
    for (int m = -1; m <= 1; m++) { int i = i0 + m; float per = haut * (1.35f + .5f * u01(h3(i, 3, 71)));
        float w = x / per + 7.3f * u01(h3(i, 9, 72)) + .55f * n1(rho / 2.7f, i * 1.37f, 5.5f); int k = (int)floorf(w); if (u01(h3(i, k, 73)) > .72f) continue;
        float v = (w - k - .5f) * per / (.5f * haut), e = ep * (1 - v * v); if (e <= 0) continue;
        float c = (i + .12f + .76f * u01(h3(i, k, 74))) * pas; r = fmaxf(r, lis(e * .5f + .007f, e * .5f - .007f, fabsf(t - c)) * cl(0, 1, e / ep * 2)); }
    return r; }

/* ---------------------------------------------------------------- tagayasan (cassia du Siam, 鉄刀木)
 * D'après les photos fournies (planches et coupe en bout) : fibres brun-noir et lignes claires de parenchyme en alternance,
 * vaisseaux logés dans les lignes claires. Lignes parallèles sur les flancs (maille), plumes dentelées sur dosse. */
/* position dans les couches : couches inclinées et ondulées par rapport à l'axe (c'est ce qui emboîte les plumes), petites ondes en travers (les dents) */
static float couche(float x, float t, float rho) {
    return rho + .045f * (x - 60) + 1.15f * sinf(TAU * x / 66 + .9f + t * .07f) + .19f * n1(x / 46, t / 3.1f, rho / 11) + .10f * n1(x / 14, t / 4.2f, 7.7f)
         + .080f * n1(x / 21, t / 1.35f, rho / 4) + .050f * n1(x / 13, t / .52f, rho / 2.6f) + .021f * n1(x / 8, t / .19f, rho / 1.4f); }
static C3 tagayasan(float x, float y, float z, float bout) {
    const float R0 = 46, ph = 298 * PI / 180, cy = R0 * cosf(ph), cz = R0 * sinf(ph), PAS = .62f;  /* coeur de l'arbre, pas moyen des lignes */
    y += .14f * n1(x / 60, 3.1f, .5f); z += .14f * n1(x / 55, 5.3f, 2.5f);
    float dy = y - cy, dz = z - cz, rho = sqrtf(dy * dy + dz * dz), t = atan2f(dz, dy) - ph + PI;
    while (t > PI) t -= TAU; while (t < -PI) t += TAU; t *= R0;
    const float t0 = t, cis = .035f * .62f * cosf(rho * .62f + .8f) * (x - 60);                /* contrefil : les fibres obliquent d'une couche à l'autre, */
    t += .035f * sinf(rho * .62f + .8f) * (x - 60);                                            /* mais les pores restent ronds et les rayons droits en coupe */
    float u = couche(x, t, rho), devers = (couche(x, t + .04f, rho) - u) / .04f;
    float q = u / PAS + .50f * n1(u / 5.2f, .5f, 21.5f) + .17f * n1(u / 1.7f, .5f, 31.5f), fr = q - floorf(q); int ib = (int)floorf(q);
    float zone = n1(u / 6.5f, x / 190, 55.5f), veine = lis(.75f, 1.75f, n1(rho / 4.4f + 2.2f, t / 40, x / 320 + 12.5f));
    float b = u01(h3(ib, 11, 4)), d = fabsf(fr - .5f) + .022f * (1 - .8f * bout) * n1(x / 2.6f, t / .030f, rho / .12f);   /* bord effiloché, fibre par fibre */
    float larg = .125f + .185f * u01(h3(ib, 5, 9)) + .050f * n1(x / 24, t / 2.6f, ib * 3.7f) + .018f * zone - .045f * veine;
    float clair = lis(.008f, -.008f, (d - larg) * PAS) * lis(.02f, .07f, larg);
    /* vaisseaux : tubes de 0,11 à 0,20 mm logés dans les lignes claires, avec un halo clair étiré en travers */
    const float MT = .44f; float lum = 0, bord = 0, gem = 0, pale = 0; int it = (int)floorf(t / MT);
    for (int m = -2; m <= 2; m++) for (int n = -1; n <= 1; n++) {
        uint32_t h = h3(it + m, ib + n, 101); if (u01(h) > .62f) continue;
        float r = .052f + .046f * tir(&h), pt = (it + m + .1f + .8f * tir(&h)) * MT, pq = ib + n + .5f + .30f * (tir(&h) - .5f);
        float f1 = TAU * tir(&h), l1 = 16 + 20 * tir(&h), f2 = TAU * tir(&h), l2 = 6 + 6 * tir(&h), g = tir(&h), g2 = tir(&h);
        pt += .080f * sinf(x * TAU / l1 + f1) + .035f * sinf(x * TAU / l2 + f2); pq += .11f * sinf(x * TAU / l1 + f2) + .05f * sinf(x * TAU / l2 + f1);
        float du = (q - pq) * PAS, dr = (du - devers * (t - pt)), dt = t - pt - cis * dr; if (fabsf(dt) > r + .22f || fabsf(du) > r + .16f) continue;
        clair = fmaxf(clair, lis(1.04f, .96f, hypotf(dt / (r + .17f), du / (r + .050f)) + .05f * (1 - .8f * bout) * n1(x / 2, t / .03f, rho / .03f)));
        float e = hypotf(dt, dr * .88f), k = lis(r + .006f, r - .006f, e);
        if (k > lum) { lum = k; bord = lis(r * .50f, r * .98f, e);
            gem = g < .30f ? lis(.80f, 1.35f, n1(x / .21f, dt / .055f + g * 90, dr / .055f)) * lis(r * .98f, r * .70f, e) : 0;
            pale = g2 < .24f ? lis(-.2f, .7f, n1(x / 1.1f, dt / .07f + g2 * 70, dr / .07f)) * lis(r * .95f, r * .6f, e) : 0; } }
    /* teintes */
    float fib = .48f * n1(x / 9, t / .085f, rho / .085f) + .42f * n1(x / 26, t / .26f, rho / .24f) + .72f * n1(x / 4, t / .022f, rho / .022f);
    C3 so = mix((C3){ 25, 13, 8 }, (C3){ 76, 43, 26 }, cl(0, 1, .20f + .34f * u01(h3(ib + (fr > .5f), 23, 6)) + .09f * zone + .10f * fib - .16f * veine));
    C3 li = mix((C3){ 104, 72, 40 }, (C3){ 160, 117, 69 }, cl(0, 1, .30f + .30f * b + .11f * zone + .13f * fib - .30f * veine));
    float ray = rayonnets(x, t0, rho, .115f, .26f, .020f);
    so = mix(so, (C3){ 106, 75, 43 }, (.36f + .28f * bout) * ray); li = mix(li, (C3){ 178, 138, 87 }, (.24f + .10f * bout) * ray);
    C3 c = mix(so, li, clair), in = mix((C3){ 54, 32, 17 }, (C3){ 27, 14, 8 }, bord);
    in = mix(in, (C3){ 58, 36, 20 }, .5f * lis(.2f, 1.4f, n1(x / 1.5f, t / .02f, rho / .02f)) * (1 - bout));   /* parois striées */
    in = mix(in, (C3){ 170, 114, 48 }, .75f * gem); in = mix(in, (C3){ 140, 112, 76 }, .50f * pale);
    c = mix(c, in, lum * (.84f + .12f * bout));
    return mul(c, 1 - .10f * bout * bout); }

/* ---------------------------------------------------------------- chêne clair : la même planche que Manche_Chene_Octogonal
 * Mêmes cernes, mêmes rayons et mêmes couleurs ; les pores, tracés en tirets dans l'image d'origine, sont ici de vrais tubes. */
static float gW[3][1901], bords[25], teinteR[25], ry[31], rw[31], pres[31][1901];
static inline float itp(const float *a, float x) { float p = cl(0, 1899.99f, (x + 20) * 10); int i = (int)p; return a[i] + (a[i + 1] - a[i]) * (p - i); }
static void charge(const char *nom) {
    FILE *f = fopen(nom, "rb"); if (!f) exit(3);
    size_t n = fread(gW, 4, 3 * 1901, f); n += fread(bords, 4, 25, f); n += fread(teinteR, 4, 25, f); n += fread(ry, 4, 31, f); n += fread(rw, 4, 31, f); n += fread(pres, 4, 31 * 1901, f);
    fclose(f); if (n != 3 * 1901 + 25 + 25 + 62 + 31 * 1901) exit(4); }
static C3 chene(float x, float y, float z, float bout, float ny, float nz) {   /* ny, nz : normale de la surface, pour l'éclat des miroirs */
    const C3 CL = { 222, 203, 170 }, FO = { 184, 158, 122 }, PO = { 138, 106, 70 }, RA = { 240, 226, 198 };
    x += 12;                                                                                    /* tronçon pris dans le manche octogonal */
    const float an = 9 * PI / 180; float t = y * cosf(an) + z * sinf(an), c = z * cosf(an) - y * sinf(an), plat = fabsf(ny * cosf(an) + nz * sinf(an));
    c += t * t / 160 + .011f * (x - 70) + .45f * itp(gW[0], x) + .10f * itp(gW[2], x);
    t += .085f * (x - 70) + .55f * itp(gW[1], x) + .07f * itp(gW[2], x) + .35f * sinf(c / 5);
    c += .030f * n1(x / 15, t / 1.6f, 1.5f) + .016f * n1(x / 7, t / .5f, 2.5f);
    int i = 0; while (i < 23 && c >= bords[i + 1]) i++;
    float ep = bords[i + 1] - bords[i], e = c - bords[i], f = e / ep;
    /* fond : bois initial clair, bois final plus soutenu, fibres et zones */
    float tard = lis(.22f, .45f, f) * (1 - .35f * lis(.8f, 1, f)), zone = n1(x / 80, t / 13, c / 13);
    float fib = .55f * n1(x / 11, t / .16f, c / .16f) + .60f * n1(x / 36, t / .80f, c / .80f) + .42f * n1(x / 7, t / .055f, c / .055f) + .62f * n1(x / 4, t / .021f, c / .021f);
    C3 o = mix(CL, FO, cl(-.35f, 1.1f, .16f + .42f * tard * teinteR[i] + .15f * fib + .12f * zone));
    /* flammes radiales du bois final : discrètes sur le fil, franches en bout comme sur le manche octogonal */
    float fl = lis(-.1f, .9f, n1(t / .62f, c / 5.5f, x / 40 + 3.5f)) * lis(.2f, .4f, f);
    o = mix(o, (C3){ 146, 116, 80 }, (.10f + .62f * bout) * fl);
    /* gros vaisseaux du bois initial, sur trois rangs */
    static const float ec[4] = { .10f, .26f, .43f, .62f }, pa[4] = { .215f, .23f, .25f, .29f }, pr[4] = { .92f, .78f, .52f, .30f }, r0[4] = { .058f, .054f, .046f, .038f };
    float pore = 0, levre = 0, thyl = 0, creux = 0;
    if (e < .90f || ep - e < .20f) for (int an2 = 0; an2 < 2; an2++) {
        int ii = i + an2; float ee = an2 ? e - ep : e; if (ii > 24 || (an2 && ep - e > .25f)) continue;
        for (int j = 0; j < 4; j++) { int it = (int)floorf(t / pa[j]);
            for (int m = -1; m <= 1; m++) {
                uint32_t h = h3(it + m, ii * 7 + j, 303); if (u01(h) > pr[j]) continue;
                float r = r0[j] + .044f * tir(&h), pt = (it + m + .5f + .60f * (tir(&h) - .5f)) * pa[j], pe = ec[j] + .15f * (tir(&h) - .5f);
                float f1 = TAU * tir(&h), l1 = 14 + 14 * tir(&h), f2 = TAU * tir(&h), l2 = 5 + 5 * tir(&h), g = .42f + .58f * tir(&h);
                pt += .085f * sinf(x * TAU / l1 + f1) + .060f * sinf(x * TAU / l2 + f2); pe += .080f * sinf(x * TAU / l1 + f2) + .055f * sinf(x * TAU / l2 + f1);
                float d = hypotf(t - pt, ee - pe); if (d > r + .06f) continue;
                g *= .62f + .38f * lis(-.9f, .5f, n1(x / 3.1f, ii * 3.3f + it + m, j * 2.7f)); g = g + (1 - g) * .55f * bout;
                float k = g * lis(r + .006f, r - .006f, d + .010f * n1(x / 1.5f, t / .03f, ee / .03f)); levre = fmaxf(levre, lis(r + .050f, r + .006f, d));
                if (k > pore) { pore = k; creux = lis(r * .35f, r * .95f, d); thyl = lis(.3f, 1.1f, n1(x / .17f, (t - pt) / .06f + 9 * j, (ee - pe) / .06f + ii)); } } } }
    o = mix(o, (C3){ 250, 236, 206 }, .26f * levre * (1 - bout));                               /* lèvre claire du pore */
    C3 cp = mix(PO, (C3){ 112, 82, 50 }, bout); cp = mix(cp, mul(cp, .80f), creux); cp = mix(cp, (C3){ 196, 168, 126 }, .22f * thyl * (1 - creux));   /* paroi dans l'ombre, thylles */
    o = mix(o, cp, .88f * pore);
    /* petits vaisseaux du bois final */
    if (f > .2f) { const float M = .19f; int it = (int)floorf(t / M), ic = (int)floorf(c / M);
        for (int m = -1; m <= 1; m++) for (int n = -1; n <= 1; n++) {
            uint32_t h = h3(it + m, ic + n, 404); if (u01(h) > .20f + .30f * fl) continue;
            float r = .016f + .018f * tir(&h), pt = (it + m + tir(&h)) * M, pc = (ic + n + tir(&h)) * M, f1 = TAU * tir(&h);
            pt += .05f * sinf(x * .8f + f1); pc += .05f * sinf(x * 1.0f + f1 * 1.7f);
            o = mix(o, PO, .52f * lis(r + .008f, r - .008f, hypotf(t - pt, c - pc))); } }
    /* gros rayons : feuilles radiales finies le long du fil, « miroirs » sur maille et tirets obliques ailleurs */
    float ra = 0, tw = t + (1 - .85f * bout) * (.020f * n1(x / 6, c / 2.1f, 8.5f) + .010f * n1(x / 1.8f, c / .6f, 9.5f));
    for (int j = 0; j < 31; j++) { float d = fabsf(tw - ry[j]); if (d > .35f) continue;
        float p = cl(0, 1, itp(pres[j], x) * 1.1f - .1f + bout), l = rw[j] * (1.5f - .5f * bout) * p;
        ra = fmaxf(ra, cl(0, 1, (l / 2 - d) / .035f + .5f) * cl(0, 1, p * 3)); }
    o = mix(o, mix(RA, (C3){ 226, 207, 172 }, .5f + .35f * n1(x / .5f, t / .05f, c / 2.5f)), (.72f + .13f * bout) * (1 - .42f * lis(.86f, .99f, plat)) * ra);
    /* petits rayons */
    o = mix(o, mix(RA, FO, .35f * (1 - bout)), (.26f + .16f * bout) * rayonnets(x, t, c, .135f, .30f, .017f) * (1 - pore));
    return mul(o, 1 - .05f * bout); }

/* ---------------------------------------------------------------- image */
int main(int n, char **v) {
    if (n < 8) { fprintf(stderr, "voir l'en-tete du fichier pour l'usage\n"); return 1; }
    static float X[20000], R[20000]; int es = atoi(v[1]), np = 0, L = atoi(v[5]), H = atoi(v[6]), ss = n > 8 ? atoi(v[8]) : 2;
    int fil = !strcmp(v[3], "fil"), carre = !strcmp(v[3], "carre"); float x0 = 0, cote = 30, oy = 0, oz = 0; FILE *f;
    if (es == 2) charge(v[2]);
    if (fil || carre) { if (!(f = fopen(v[4], "r"))) return 2; while (np < 20000 && fscanf(f, "%f %f", X + np, R + np) == 2) np++; fclose(f); }
    else sscanf(v[4], "%f,%f,%f,%f", &x0, &cote, &oy, &oz);
    uint8_t *im = malloc((size_t)L * H * 3);
#pragma omp parallel for schedule(dynamic, 8)
    for (int j = 0; j < H; j++) for (int i = 0; i < L; i++) {
        float r = 0, g = 0, b = 0;
        for (int p = 0; p < ss; p++) for (int q = 0; q < ss; q++) {
            float fx = (i + (p + .5f) / ss) / L, fy = 1 - (j + (q + .5f) / ss) / H, x, y, z, bt = 1, ny = 0, nz = 0;
            if (fil || carre) {
                x = X[0] + (X[np - 1] - X[0]) * fy; int lo = 0, hi = np - 1;
                while (hi - lo > 1) { int m = (lo + hi) / 2; if (X[m] <= x) lo = m; else hi = m; }
                float w = (R[hi] - R[lo]) / (X[hi] - X[lo] + 1e-9f), ra = R[lo] + w * (x - X[lo]); bt = w * w > .02f && fil ? fabsf(w) / sqrtf(1 + w * w) : 0;
                if (fil) { ny = cosf(TAU * fx); nz = sinf(TAU * fx); y = ra * ny; z = ra * nz; }
                else { int k = (int)(fx * 4) & 3; float s = (fx * 4 - floorf(fx * 4)) * 2 - 1;            /* parois +Y, +Z, -Y, -Z */
                    y = (k == 0 ? 1 : k == 1 ? -s : k == 2 ? -1 : s) * ra; z = (k == 0 ? s : k == 1 ? 1 : k == 2 ? -s : -1) * ra; }
            } else { x = x0; y = oy + (fx - .5f) * cote; z = oz + (fy - .5f) * cote; }                    /* y vers la droite, z vers le haut */
            C3 o = es == 1 ? tagayasan(x, y, z, bt) : chene(x, y, z, bt, ny, nz); r += o.r; g += o.g; b += o.b; }
        float w = 1.f / (ss * ss); uint8_t *p = im + ((size_t)j * L + i) * 3;
        p[0] = cl(0, 255, r * w + .5f); p[1] = cl(0, 255, g * w + .5f); p[2] = cl(0, 255, b * w + .5f); }
    if (!(f = fopen(v[7], "wb"))) return 5;
    fprintf(f, "P6\n%d %d\n255\n", L, H); fwrite(im, 3, (size_t)L * H, f); fclose(f); return 0; }
