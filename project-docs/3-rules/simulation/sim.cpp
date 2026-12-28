// Balance test for the footmen game, 4 races. Simplified model, NOT the game itself.
// Reads units.csv and, from the same folder, heroes.csv, upgrades.csv, damage_table.csv.
// Build: g++ -O2 -fopenmp -o sim sim.cpp
// Use:   ./sim units.csv <test> <matches> <players per team> [seed=N] [name=value ...]
// Tests: main  random race and spending style per player
//        race  each of the four teams plays one race
//        strat each of the four teams plays one spending style
//        mix   everybody spends balanced, random races
//        skill one team has 25 % stronger heroes
//        duel  12 against 12 soldiers, every race against every race
// Not in the model: hero abilities one by one (every hero has the same area spell), mana, walls,
// the turning bridge, human decisions.
#include <bits/stdc++.h>
using namespace std;
typedef float F;
enum { HUMAN, ORC, ELF, UNDEAD, NR };
const char *RN[] = {"Menschen", "Orcs", "Elfen", "Untote"};
enum { TECH, ARMY, HERO, MIX, NS };
const char *SN[] = {"Stufen", "Waffen", "Held", "Gemischt"};
enum { NORMAL, PIERCE, MAGIC, SIEGE };

struct UnitType {
  string n;
  int race, tier;
  F hp, ar;
  int at;
  F dm;
  int dt;
  F cd, rg, sp, rad, gold, xp;
  int cap;
};
struct HeroType {
  string n, de;
  int race;
  F hp, hpl, dps, rg, sp;
};
vector<UnitType> UT;
int UI[NR][6];
vector<HeroType> HT;
vector<int> HR[NR];
F TB[4][5];
struct Rules {
  // from upgrades.csv
  F tc[6] = {0}, wpC, wpG, wpP, arP, item, itemC, itemG, itemA = 0, itemS = 0;
  int wpMax, itemMax;
  F rcC, rcG;
  F huLife, huShield, orSpeed, orDmg, orLow, orLowSpeed;
  F elDodge, elDodgeLvl, drChance, drChanceLvl, drLife, drBack;
  // from match.json (keep in step by hand)
  F wave = 8;
  int cap = 24;
  F hill = 2.5f, heroB = 267, invul = 300, storm = 1200, stormK = .10f, decay = 2;
  F baseHp[6] = {7000, 7250, 7500, 8500, 10000, 12000};
  F siegeEvery = 48, tower = 60;
  int towerN = 2;
  // model only
  F spell = 95, spellCd = 9, drDelay = 2;
  F aiHero = 0;
};
struct Rng {
  uint64_t s;
  void seed(uint64_t x) {
    s = x * 0x9E3779B97F4A7C15ull + 0x1234567;
    next();
    next();
  }
  uint64_t next() {
    s += 0x9E3779B97F4A7C15ull;
    uint64_t z = s;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBull;
    return z ^ (z >> 31);
  }
  F f() { return (next() >> 40) * (1.f / 16777216.f); }
  int i(int n) { return next() % n; }
};
struct U {
  F x, y, hp, mx, cd;
  int p, t;
  bool a;
  F down = 0;
  bool back = false;
  int tg = -1;
};  // tg: current target, looked up again every third step or when it falls; down: seconds until it stands up again
struct P {
  int team, race, strat, hero = 0, tier = 0, wp = 0, ar = 0, rc = 0, it = 0, lvl = 1;
  F gold = 100, xp = 0, hx, hy, hhp, hmx, dead = 0, sc = 0, bhp, bmx, bx, by;
  bool out = false;
  F sk = 1, sg = 0;
  F e5 = 0, e10 = 0, e15 = 0, out_t = 0, it6 = 0, spent = 0;
  int deaths = 0;
  F T[6] = {0};
};
struct Team {
  F tx = 0, ty = 0, think = 0;
  int mode = 0, foe = -1;
};
struct Res {
  F t;
  int win;
  F first = -1;
  vector<P> p;
  vector<int> lead;
  int mx = 0;
};

struct Cell {
  int x, y, ring;
};
static const vector<Cell> ring = [] {
  vector<Cell> v;
  for (int k = 0; k <= 4; k++)
    for (int y = -k; y <= k; y++)
      for (int x = -k; x <= k; x++)
        if (max(abs(x), abs(y)) == k) v.push_back({x, y, k});
  return v;
}();
struct Sim {
  Rules r;
  Rng g;
  vector<U> u;
  vector<P> p;
  Team tm[4];
  F t = 0;
  int NP;
  static const int G = 36;
  vector<int> gr[G * G][4];
  unsigned char mask[G * G];  // soldiers per cell and team; mask: teams present
  F rnd() { return g.f(); }
  static F d2(F a, F b, F c, F d) { return (a - c) * (a - c) + (b - d) * (b - d); }
  static int cell(F x, F y) {
    const F W = 80;
    int a = min(G - 1, max(0, int((x + W) / (2 * W) * G))), b = min(G - 1, max(0, int((y + W) / (2 * W) * G)));
    return b * G + a;
  }
  static F armr(F a) { return 1 / (1 + .06f * a); }
  F power(const P &q) { return (1 + .10f * (q.lvl - 1)) * (1 + r.item * q.it) * q.sk; }
  F lifeMul(const P &q) { return 1 + r.arP * q.ar + (q.race == HUMAN ? r.huLife * q.rc : 0) + (q.race == UNDEAD ? r.drLife * q.rc : 0); }
  F dodge(const U &a) {
    const P &q = p[a.p];
    return q.race != ELF ? 0 : (UT[a.t].tier == 0 ? r.elDodge : 0) + r.elDodgeLvl * q.rc;
  }
  // how much longer a soldier lasts than its life says: armor, dodging, standing up again. Only used by the computer players to judge strength
  F tough(const U &a) {
    const P &q = p[a.p];
    const UnitType &w = UT[a.t];
    F f = (1 + .06f * w.ar) / (1 - dodge(a));
    if (q.race == UNDEAD && w.tier == 0 && !a.back) f *= 1 + (r.drChance + r.drChanceLvl * q.rc) * r.drBack;
    return f;
  }
  void add(int i, int tier) {
    P &q = p[i];
    U a;
    a.t = UI[q.race][tier];
    a.x = q.bx * .88f + rnd() * 6 - 3;
    a.y = q.by * .88f + rnd() * 6 - 3;
    a.mx = a.hp = UT[a.t].hp * lifeMul(q);
    a.cd = rnd();
    a.p = i;
    a.a = true;
    u.push_back(a);
  }
  void die(int v, int by) {
    U &a = u[v];
    UnitType &w = UT[a.t];
    P &q = p[by], &own = p[a.p];
    if (!a.back) {  // the second death of a returned soldier pays nothing
      q.gold += w.gold;
      for (auto &o : p)
        if (o.team == q.team && o.dead <= 0 && d2(o.hx, o.hy, a.x, a.y) < 625) o.xp += w.xp * .45f;
      if (own.race == UNDEAD && w.tier == 0 && !own.out && rnd() < r.drChance + r.drChanceLvl * own.rc) {
        a.back = true;
        a.down = r.drDelay;
        a.hp = 1;
        return;
      }
    }
    a.a = false;
  }
  // attack: true for normal attacks (can be dodged), false for spells and siege shots
  void hurt(int v, F dm, int dt_, int by, bool attack) {
    U &a = u[v];
    if (!a.a || a.down > 0) return;
    if (attack && dt_ != SIEGE) {
      F d = dodge(a);
      if (d > 0 && rnd() < d) return;
    }
    UnitType &w = UT[a.t];
    a.hp -= dm * TB[dt_][w.at] * armr(w.ar);
    if (a.hp <= 0) die(v, by);
  }

  void spend(P &q) {
    F c = 1e9;
    int w = -1;
    auto up = [&](int l) { return l >= r.wpMax ? 1e9f : r.wpC * pow(r.wpG, (F)l); };
    F ct = q.tier < 5 ? r.tc[q.tier + 1] : 1e9f, cw = up(q.wp), ca = up(q.ar), cr = q.rc < 3 ? r.rcC + r.rcG * q.rc : 1e9f,
      ci = q.it < r.itemMax ? r.itemC * (1 + r.itemG * q.it) : 1e9f;
    auto weap = [&] {
      w = cw <= ca ? 1 : 2;
      c = min(cw, ca);
    };
    if (q.strat == TECH) {
      if (q.tier < 5) {
        w = 0;
        c = ct;
      } else
        weap();
    } else if (q.strat == ARMY) {
      if (min(q.wp, q.ar) < 6)
        weap();
      else if (q.rc < 3) {
        w = 3;
        c = cr;
      } else if (q.tier < 5) {
        w = 0;
        c = ct;
      }
    } else if (q.strat == HERO) {
      if (q.it < r.itemMax) {
        w = 4;
        c = ci;
      } else if (q.tier < 5) {
        w = 0;
        c = ct;
      } else {
        w = 1;
        c = cw;
      }
    } else {
      int a = q.wp + q.ar;
      if (q.tier < 1) {
        w = 0;
        c = ct;
      } else if (a < 2 * q.tier && a < 10)
        weap();
      else if (q.rc < q.tier - 1 && q.rc < 3) {
        w = 3;
        c = cr;
      } else if (q.it < q.tier - 1) {
        w = 4;
        c = ci;
      } else if (q.tier < 5) {
        w = 0;
        c = ct;
      } else
        weap();
    }
    if (w < 0 || c > 1e8 || q.gold < c) return;
    q.gold -= c;
    q.spent += c;
    if (w == 4 && q.it == 5) q.it6 = t;
    if (w == 0) {
      q.tier++;
      q.T[q.tier] = t;
      F f = q.bhp / q.bmx;
      q.bmx = r.baseHp[q.tier];
      q.bhp = f * q.bmx;
    } else if (w == 1)
      q.wp++;
    else if (w == 2)
      q.ar++;
    else if (w == 3)
      q.rc++;
    else
      q.it++;
  }

  Res run(int per, vector<int> race, vector<int> st, uint64_t seed, vector<F> sk) {
    g.seed(seed);
    NP = 4 * per;
    memset(mask, 1, sizeof mask);
    p.assign(NP, P());
    Res z;
    const F cx[4] = {-68, 68, 68, -68}, cy[4] = {-68, -68, 68, 68};
    for (int i = 0; i < NP; i++) {
      P &q = p[i];
      q.team = i / per;
      q.race = race[i];
      q.strat = st[i];
      q.sk = sk[i];
      q.hero = HR[q.race][g.i(HR[q.race].size())];
      int s = i % per;
      F ox = s == 1 ? 14 : 0, oy = s == 2 ? 14 : 0;
      q.bx = cx[q.team] + (cx[q.team] > 0 ? -ox : ox);
      q.by = cy[q.team] + (cy[q.team] > 0 ? -oy : oy);
      q.hx = q.bx * .9f;
      q.hy = q.by * .9f;
      q.hmx = q.hhp = HT[q.hero].hp;
      q.bhp = q.bmx = r.baseHp[0];
    }
    F spawn = 2, sge = r.siegeEvery, ns = 60;
    int tick = 0;
    bool fresh = true;
    const F dt = .25f;
    vector<int> cnt(NP), hb(NP), sb(NP), near;
    vector<F> hd(NP), sd(NP);
    while (t < 3000) {
      t += dt;
      spawn -= dt;
      fill(cnt.begin(), cnt.end(), 0);
      F sx[4] = {0}, sy[4] = {0}, pw[4] = {0};
      int tc[4] = {0}, hc[4] = {0};
      for (auto &a : u)
        if (a.a) {
          P &q = p[a.p];
          cnt[a.p] += UT[a.t].cap;
          int k = q.team;
          if (a.down > 0) {
            a.down -= dt;
            if (a.down > 0) continue;
            a.hp = a.mx * r.drBack;
            a.cd = .5f;
          }
          sx[k] += a.x;
          sy[k] += a.y;
          tc[k]++;
          pw[k] += a.hp * tough(a) / 470 * UT[a.t].dm / UT[a.t].cd / 17.8f * (1 + r.wpP * q.wp);
          if (a.x * a.x + a.y * a.y < 196) hc[k]++;
        }
      // the computer players also count heroes when they compare strength (same formula as for soldiers)
      if (r.aiHero)
        for (auto &q : p)
          if (q.dead <= 0) pw[q.team] += r.aiHero * q.hhp / 420 * HT[q.hero].dps * power(q) / 17.8f;
      int tot = 0;
      for (int k = 0; k < 4; k++) {
        tot += tc[k];
        if (tc[k]) {
          sx[k] /= tc[k];
          sy[k] /= tc[k];
        }
      }
      z.mx = max(z.mx, tot);
      bool live[4] = {0};
      F bh[4] = {0};
      for (auto &q : p)
        if (!q.out) {
          live[q.team] = true;
          bh[q.team] += q.bhp / q.bmx;
        }
      int nl = 0, ld = 0;
      for (int k = 0; k < 4; k++) nl += live[k];
      if (t >= ns) {
        int mi = (int)round(ns / 60);
        for (auto &q : p) {
          if (mi == 5) q.e5 = q.spent + q.gold;
          if (mi == 10) q.e10 = q.spent + q.gold;
          if (mi == 15) q.e15 = q.spent + q.gold;
        }
        F lp = -1;
        for (int k = 0; k < 4; k++) {
          F v = 0;
          for (auto &q : p)
            if (q.team == k && !q.out) v += q.tier * 3 + q.wp + q.ar + q.rc + q.it * .7f + q.lvl * .6f + q.bhp / q.bmx * 2 + 3;
          if (v > lp) {
            lp = v;
            ld = k;
          }
        }
        z.lead.push_back(ld);
        ns += 60;
      }
      if (nl <= 1) break;
      if (spawn <= 0) {
        spawn = r.wave;
        for (int i = 0; i < NP; i++)
          if (!p[i].out) {
            if (cnt[i] < r.cap) add(i, 0);
            if (cnt[i] + 1 < r.cap) add(i, min(p[i].tier, 4));
          }
      }
      sge -= dt;
      if (sge <= 0) {
        sge = r.siegeEvery;
        for (int i = 0; i < NP; i++)
          if (!p[i].out && p[i].tier == 5 && cnt[i] < r.cap) add(i, 5);
      }
      int hk = -1, hm = 3, hs = 0;
      for (int k = 0; k < 4; k++) {
        hs += hc[k];
        if (hc[k] > hm) {
          hm = hc[k];
          hk = k;
        }
      }
      if (hk >= 0 && hm < hs * .55f) hk = -1;
      bool storm = t > r.storm;
      for (auto &q : p) {
        if (live[q.team]) q.gold += (1 + (q.team == hk ? r.hill : 0)) * dt;
        if (!q.out) spend(q);
        while (q.lvl < 18 && q.xp >= 60.f * q.lvl * (q.lvl + 1)) q.lvl++;
        HeroType &h = HT[q.hero];
        q.hmx = (h.hp + h.hpl * (q.lvl - 1)) * (1 + r.item * q.it);
        if (q.dead > 0) {
          q.dead -= dt;
          if (q.dead <= 0) {
            q.hhp = q.hmx;
            q.hx = q.bx * .9f;
            q.hy = q.by * .9f;
          }
        } else
          q.hhp = min(q.hmx, q.hhp + dt * (d2(q.hx, q.hy, q.bx, q.by) < 250 ? q.hmx * .05f : 4.f));
        q.sc -= dt * ((q.hx * q.hx + q.hy * q.hy < 196) ? 1.35f : 1);
        if (!q.out) q.bhp = min(q.bmx, q.bhp + (storm ? 0 : 6 * dt));
      }
      for (int k = 0; k < 4; k++)
        if (live[k]) {
          Team &m = tm[k];
          m.think -= dt;
          if (m.think > 0) continue;
          m.think = 1.5f + rnd() * 2;
          int b = -1;
          F bv = -1e9;
          for (int j = 0; j < 4; j++)
            if (j != k && live[j]) {
              F v = -pw[j] * .5f - bh[j] * 5 + rnd() * 22 - (abs(j - k) == 2 ? 4 : 0);
              if (j == m.foe) v += 8;
              if (v > bv) {
                bv = v;
                b = j;
              }
            }
          m.foe = b;
          bool th = false;
          for (int j = 0; j < 4; j++)
            if (j != k && tc[j] > 5 && d2(sx[j], sy[j], p[k * per].bx, p[k * per].by) < 1100) th = true;
          F frac = pw[k] / max(1.f, pw[b]);
          m.mode = th ? 2 : (t > r.invul - 25 && (frac > 1.25f || (storm && frac > .8f) || bh[b] < per * .45f)) ? 1 : 0;
          if (m.mode == 1) {
            int bb = -1;
            F bd = 1e9;
            for (int i = 0; i < NP; i++)
              if (p[i].team == b && !p[i].out) {
                F d = d2(p[i].bx, p[i].by, sx[k], sy[k]) + p[i].bhp * .05f;
                if (d < bd) {
                  bd = d;
                  bb = i;
                }
              }
            m.tx = p[bb].bx;
            m.ty = p[bb].by;
          } else if (m.mode == 2) {
            m.tx = p[k * per].bx * .85f;
            m.ty = p[k * per].by * .85f;
          } else
            m.tx = m.ty = 0;
        }
      for (int c = 0; c < G * G; c++)
        if (mask[c]) {
          mask[c] = 0;
          for (auto &l : gr[c]) l.clear();
        }
      for (int k = 0; k < (int)u.size(); k++)
        if (u[k].a && u[k].down <= 0) {
          int c = cell(u[k].x, u[k].y), e = p[u[k].p].team;
          gr[c][e].push_back(k);
          mask[c] |= 1 << e;
        }
      fill(hd.begin(), hd.end(), 0);
      fill(sd.begin(), sd.end(), 0);
      fill(hb.begin(), hb.end(), -1);
      fill(sb.begin(), sb.end(), -1);
      // heroes
      for (int i = 0; i < NP; i++) {
        P &q = p[i];
        if (q.dead > 0 || !live[q.team]) continue;
        HeroType &h = HT[q.hero];
        Team &m = tm[q.team];
        bool flee = q.hhp < q.hmx * .28f;
        F ang = i * 2.1f, tx = flee ? q.bx : m.tx + cos(ang) * 4, ty = flee ? q.by : m.ty + sin(ang) * 4;
        if (!flee && tc[q.team] > 4 && m.mode != 2) {
          const F f = .75f;
          tx = tx * (1 - f) + sx[q.team] * f + (m.tx - sx[q.team]) * .12f;
          ty = ty * (1 - f) + sy[q.team] * f + (m.ty - sy[q.team]) * .12f;
        }
        F dx = tx - q.hx, dy = ty - q.hy, d = sqrt(dx * dx + dy * dy);
        if (d > 1.5f) {
          q.hx += dx / d * h.sp * dt;
          q.hy += dy / d * h.sp * dt;
        }
        int c = cell(q.hx, q.hy);
        near.clear();
        for (int yy = -2; yy <= 2; yy++)
          for (int xx = -2; xx <= 2; xx++) {
            int a = c % G + xx, b = c / G + yy;
            if (a < 0 || b < 0 || a >= G || b >= G) continue;
            if (mask[b * G + a] & ~(1 << q.team))
              for (int e = 0; e < 4; e++)
                if (e != q.team)
                  for (int k : gr[b * G + a][e])
                    if (u[k].a && d2(u[k].x, u[k].y, q.hx, q.hy) < 64) near.push_back(k);
          }
        F pwv = power(q);
        if (q.sc <= 0 && near.size() >= 4) {
          q.sc = r.spellCd;
          for (int n = 0; n < (int)near.size() && n < 9; n++) hurt(near[n], r.spell * pwv, MAGIC, i, false);
          for (int j = 0; j < NP; j++)
            if (p[j].team != q.team && p[j].dead <= 0 && d2(p[j].hx, p[j].hy, q.hx, q.hy) < 64) {
              hd[j] += r.spell * pwv * .75f;
              hb[j] = i;
            }
        }
        if (near.size())
          hurt(near[0], h.dps * pwv * dt, NORMAL, i, true);
        else
          for (int j = 0; j < NP; j++)
            if (p[j].team != q.team && !p[j].out && t > r.invul && d2(p[j].bx, p[j].by, q.hx, q.hy) < 80) {
              sd[j] += h.dps * pwv * dt * .5f;
              sb[j] = i;
            }
      }
      // soldiers
      for (int k = 0; k < (int)u.size(); k++) {
        U &a = u[k];
        if (!a.a || a.down > 0) continue;
        P &q = p[a.p];
        UnitType &w = UT[a.t];
        Team &m = tm[q.team];
        a.cd -= dt;
        int c = cell(a.x, a.y), bk = -1;
        F bd = max(100.f, w.rg * w.rg);
        int rr = w.rg > 9 ? 4 : 2;
        const int foes = 15 & ~(1 << q.team);
        // cells from the inside out; cells farther away than the best enemy so far are skipped
        const F CS = 160.f / G;
        bool look = (k + tick) % 3 == 0 || fresh;
        if (a.tg >= 0 && (!u[a.tg].a || u[a.tg].down > 0)) a.tg = -1, look = true;
        if (!look && a.tg >= 0) {
          bk = a.tg;
          bd = d2(a.x, a.y, u[bk].x, u[bk].y);
        }
        if (look)
          for (auto &o : ring) {
            if (o.ring > rr) break;
            if ((o.ring - 1) * CS > 0 && (o.ring - 1) * (o.ring - 1) * CS * CS > bd) break;
            int gx = c % G + o.x, gy = c / G + o.y;
            if (gx < 0 || gy < 0 || gx >= G || gy >= G || !(mask[gy * G + gx] & foes)) continue;
            for (int e = 0; e < 4; e++)
              if (e != q.team)
                for (int v : gr[gy * G + gx][e])
                  if (u[v].a && u[v].down <= 0) {
                    F d = d2(a.x, a.y, u[v].x, u[v].y);
                    if (d < bd) {
                      bd = d;
                      bk = v;
                    }
                  }
          }
        a.tg = bk;
        int hk2 = -1;
        F hbd = bd * .8f;
        for (int j = 0; j < NP; j++)
          if (p[j].team != q.team && p[j].dead <= 0) {
            F d = d2(a.x, a.y, p[j].hx, p[j].hy);
            if (d < hbd) {
              hbd = d;
              hk2 = j;
            }
          }
        int bj = -1;
        F bb = 400;
        if (t > r.invul)
          for (int j = 0; j < NP; j++)
            if (p[j].team != q.team && !p[j].out) {
              F d = d2(a.x, a.y, p[j].bx, p[j].by);
              if (d < bb) {
                bb = d;
                bj = j;
              }
            }
        F gx, gy, need;
        int wt = 0;
        if (w.dt == SIEGE && bj >= 0) {
          gx = p[bj].bx;
          gy = p[bj].by;
          need = w.rg + 4;
          wt = 3;
        } else if (hk2 >= 0) {
          gx = p[hk2].hx;
          gy = p[hk2].hy;
          need = w.rg + w.rad + .4f;
          wt = 2;
        } else if (bk >= 0) {
          gx = u[bk].x;
          gy = u[bk].y;
          need = w.rg + w.rad;
          wt = 1;
        } else if (bj >= 0) {
          gx = p[bj].bx;
          gy = p[bj].by;
          need = w.rg + 4;
          wt = 3;
        } else {
          F an = k * 2.4f, ra = .7f * sqrt((F)(k % 90));
          gx = m.tx + cos(an) * ra;
          gy = m.ty + sin(an) * ra;
          need = 1;
        }
        F dx = gx - a.x, dy = gy - a.y, d = sqrt(dx * dx + dy * dy) + 1e-4f;
        if (d > need) {
          F v = min(d, w.sp * dt);
          a.x += dx / d * v + (rnd() - .5f) * .1f;
          a.y += dy / d * v + (rnd() - .5f) * .1f;
        } else if (wt && a.cd <= 0) {
          F sp = q.race == ORC && a.hp < a.mx * r.orLow ? 1 + r.orLowSpeed + 0 : 1;
          if (q.race == ORC) sp += r.orSpeed * q.rc;
          a.cd = w.cd / sp;
          F dm = w.dm * (1 + r.wpP * q.wp) * (q.race == ORC ? 1 + r.orDmg * q.rc : 1);
          if (r.itemS > 0 && q.it && q.dead <= 0 && d2(a.x, a.y, q.hx, q.hy) < 144) dm *= 1 + r.itemS * q.it;
          if (wt == 1) {
            if (p[u[bk].p].race == HUMAN && w.dt == PIERCE && UT[u[bk].t].tier == 0) dm *= 1 - r.huShield;
            hurt(bk, dm, w.dt, a.p, true);
            if (w.dt == SIEGE) {
              int zz = 0, cl = cell(gx, gy);
              for (int e = 0; e < 4; e++)
                if (e != q.team)
                  for (int v : gr[cl][e])
                    if (v != bk && zz < 5) {
                      hurt(v, dm * .5f, SIEGE, a.p, false);
                      zz++;
                    }
            }
          } else if (wt == 2) {
            hd[hk2] += dm * TB[w.dt][4] * .8f;
            hb[hk2] = a.p;
          } else {
            sd[bj] += dm * TB[w.dt][3] * (storm ? 1 + r.stormK * (t - r.storm) / 60 : 1);
            sb[bj] = a.p;
          }
        }
      }
      fresh = false;
      tick++;
      // heroes and barracks take their damage
      for (int j = 0; j < NP; j++) {
        P &q = p[j];
        if (q.dead <= 0 && hd[j] > 0) {
          q.hhp -= hd[j] * armr(r.itemA * q.it);
          if (q.hhp <= 0) {
            q.dead = 8 + q.lvl * 1.6f;
            q.deaths++;
            P &o = p[hb[j]];
            o.gold += r.heroB;
            for (auto &x : p)
              if (x.team == o.team) x.xp += 60 + 10 * q.lvl;
          }
        }
        if (q.out) continue;
        q.sg += dt;
        if (q.sg >= 1) {
          q.sg = 0;
          int n = 0;
          for (int k = 0; k < (int)u.size() && n < r.towerN; k++)
            if (u[k].a && u[k].down <= 0 && p[u[k].p].team != q.team && d2(u[k].x, u[k].y, q.bx, q.by) < 200) {
              hurt(k, r.tower, PIERCE, j, true);
              n++;
            }
        }
        q.bhp -= sd[j] * armr(5);
        if (storm) q.bhp -= r.decay * (t - r.storm) / 60 * dt;  // final phase: every barracks crumbles, faster each minute
        if (q.bhp <= 0) {
          q.out = true;
          q.out_t = t;
          if (z.first < 0) z.first = t;
          for (auto &a : u)
            if (a.p == j) a.a = false;
          int by = sb[j] >= 0 ? p[sb[j]].team : -1;
          F share = 600.f / per;
          for (auto &x : p) {
            if (x.team == by) x.gold += share;
            if (x.team == q.team && !x.out && &x != &q) x.gold += q.gold / per;
          }
          bool l = false;
          for (auto &x : p)
            if (x.team == q.team && !x.out) l = true;
          if (!l)
            for (auto &x : p)
              if (x.team == q.team) x.dead = 1e9;
        }
      }
      if ((int)u.size() > 2 * tot + 40) {
        size_t n = 0;
        for (auto &a : u)
          if (a.a) u[n++] = a;
        u.resize(n);
        fresh = true;
      }
    }
    z.t = t;
    z.win = -1;
    F b = -1;
    for (int k = 0; k < 4; k++) {
      F v = 0;
      for (auto &q : p)
        if (q.team == k && !q.out) v += 1 + q.bhp / q.bmx;
      v += rnd() * .01f;
      if (v > b) {
        b = v;
        z.win = k;
      }
    }
    z.p = p;
    return z;
  }
};

vector<vector<string>> csv(const string &f) {
  ifstream i(f);
  if (!i) {
    fprintf(stderr, "fehlt: %s\n", f.c_str());
    exit(1);
  }
  vector<vector<string>> o;
  string l;
  getline(i, l);
  while (getline(i, l)) {
    if (l.size() && l.back() == '\r') l.pop_back();
    vector<string> c;
    stringstream s(l);
    string x;
    while (getline(s, x, ',')) c.push_back(x);
    if (l.size() && l.back() == ',') c.push_back("");
    if (c.size()) o.push_back(c);
  }
  return o;
}
int raceId(const string &s) {
  return s == "Human" ? HUMAN : s == "Orc" ? ORC : s == "Elf" ? ELF : s == "Undead" ? UNDEAD : (fprintf(stderr, "Volk? %s\n", s.c_str()), exit(1), 0);
}
int AT(const string &s) { return s == "Light" ? 0 : s == "Medium" ? 1 : s == "Heavy" ? 2 : s == "Fortified" ? 3 : 4; }
int DT(const string &s) { return s == "Normal" ? NORMAL : s == "Pierce" ? PIERCE : s == "Magic" ? MAGIC : SIEGE; }
vector<F> nums(const string &s) {
  vector<F> v;
  for (size_t i = 0; i < s.size();)
    if (isdigit(s[i])) {
      size_t e = i;
      while (e < s.size() && (isdigit(s[e]) || (s[e] == '.' && e + 1 < s.size() && isdigit(s[e + 1])))) e++;
      v.push_back(stof(s.substr(i, e - i)));
      i = e;
    } else
      i++;
  return v;
}
void load(const string &f, Rules &r) {
  string dir = f.find('/') == string::npos ? "" : f.substr(0, f.rfind('/') + 1);
  for (auto &c : csv(f)) {
    if (c.size() < 18) {
      fprintf(stderr, "Spalten? %s\n", c[0].c_str());
      exit(1);
    }
    UnitType a;
    a.n = c[0];
    a.race = raceId(c[1]);
    a.tier = stoi(c[2]);
    a.hp = stof(c[5]);
    a.ar = stof(c[6]);
    a.at = AT(c[7]);
    a.dm = stof(c[8]);
    a.dt = DT(c[9]);
    a.cd = stof(c[10]);
    a.rg = stof(c[11]);
    a.sp = stof(c[12]);
    a.rad = stof(c[13]);
    a.gold = stof(c[14]);
    a.xp = stof(c[15]);
    a.cap = stoi(c[16]);
    UI[a.race][a.tier] = UT.size();
    UT.push_back(a);
  }
  for (auto &c : csv(dir + "heroes.csv")) {
    HeroType h;
    h.n = c[0];
    h.race = raceId(c[1]);
    h.de = c[2];
    h.hp = stof(c[5]);
    h.hpl = stof(c[6]);
    h.dps = stof(c[7]) / stof(c[8]);
    h.rg = stof(c[9]);
    h.sp = stof(c[10]);
    HR[h.race].push_back(HT.size());
    HT.push_back(h);
  }
  for (auto &c : csv(dir + "damage_table.csv"))
    for (int k = 0; k < 5; k++) TB[DT(c[0])][k] = stof(c[k + 1]);
  for (auto &c : csv(dir + "upgrades.csv")) {
    string n = c[0];
    F cost = stof(c[3]);
    auto g = nums(c[4]), e = nums(c[5]), t = nums(c[6]);
    if (n.substr(0, 4) == "Tier") r.tc[n[4] - '0'] = cost;
    if (n == "Weapon") {
      r.wpC = cost;
      r.wpG = g[0];
      r.wpP = e[0] / 100;
      r.wpMax = stoi(c[2]);
    }
    if (n == "Armor") r.arP = e[0] / 100;
    if (n == "HeroItem") {
      r.itemC = cost;
      r.itemG = g[0] / 100;
      r.item = e[0] / 100;
      r.itemS = e.size() > 1 ? e[1] / 100 : 0;
      r.itemMax = stoi(c[2]);
    }
    if (n == "RacialHuman") {
      r.rcC = cost;
      r.rcG = g[0];
      r.huLife = e[0] / 100;
      r.huShield = t[0] / 100;
    }
    if (n == "RacialOrc") {
      r.orSpeed = e[0] / 100;
      r.orDmg = e[1] / 100;
      r.orLow = t[0] / 100;
      r.orLowSpeed = t[1] / 100;
    }
    if (n == "RacialElf") {
      r.elDodgeLvl = e[0] / 100;
      r.elDodge = t[0] / 100;
    }
    if (n == "RacialUndead") {
      r.drChanceLvl = e[0] / 100;
      r.drLife = e[1] / 100;
      r.drChance = t[0] / 100;
      r.drBack = t[1] / 100;
    }
  }
}

// 12 against 12 on a line, walking and range included, no upgrades, traits at level 0
int duel(Rules &r, int n, uint64_t seed) {
  for (int t = 0; t < 5; t++) {
    printf("Stufe %d (Zeile gewinnt gegen Spalte, %%)\n%12s", t, "");
    for (int b = 0; b < NR; b++) printf("%12s", RN[b]);
    puts("");
    for (int A = 0; A < NR; A++) {
      printf("%12s", RN[A]);
      for (int B = 0; B < NR; B++) {
        if (A == B) {
          printf("%12s", "-");
          continue;
        }
        int win = 0;
        for (int m = 0; m < n; m++) {
          Rng g;
          g.seed(seed + m);
          struct S {
            F hp, mx, cd, x, down;
            bool back;
            UnitType *t;
            int race;
          };
          vector<S> a[2];
          int rc[2] = {A, B};
          for (int s = 0; s < 2; s++)
            for (int i = 0; i < 12; i++) {
              UnitType *q = &UT[UI[rc[s]][i % 2 ? t : 0]];
              a[s].push_back({q->hp, q->hp, g.f(), (s ? 1 : -1) * (12 + g.f() * 3), 0, false, q, rc[s]});
            }
          for (int step = 0; step < 6000 && a[0].size() && a[1].size(); step++) {
            for (int ss = 0; ss < 2; ss++) {
              int s = (ss + step) % 2;
              for (auto &q : a[s]) {
                if (q.hp <= 0) continue;
                if (q.down > 0) {
                  q.down -= .1f;
                  if (q.down <= 0) q.hp = q.mx * r.drBack;
                  continue;
                }
                q.cd -= .1f;
                S *o = 0;
                F bd = 1e9;
                int ties = 0;
                for (auto &e : a[1 - s])
                  if (e.hp > 0 && e.down <= 0) {
                    F d = fabs(e.x - q.x);
                    if (d < bd - .8f) {
                      bd = d;
                      o = &e;
                      ties = 1;
                    } else if (d < bd + .8f && g.i(++ties) == 0)
                      o = &e;
                  }
                if (!o) continue;
                F d = fabs(o->x - q.x);
                if (d > q.t->rg + .8f) {
                  q.x += (o->x > q.x ? 1 : -1) * q.t->sp * .1f;
                  continue;
                }
                if (q.cd > 0) continue;
                q.cd = q.t->cd / (q.race == ORC && q.hp < q.mx * r.orLow ? 1 + r.orLowSpeed : 1);
                if (o->race == ELF && o->t->tier == 0 && g.f() < r.elDodge) continue;
                F dm = q.t->dm * TB[q.t->dt][o->t->at] / (1 + .06f * o->t->ar);
                if (o->race == HUMAN && o->t->tier == 0 && q.t->dt == PIERCE) dm *= 1 - r.huShield;
                o->hp -= dm;
                if (o->hp <= 0 && o->race == UNDEAD && o->t->tier == 0 && !o->back && g.f() < r.drChance) {
                  o->back = true;
                  o->down = 2;
                  o->hp = 1;
                }
              }
            }
            for (int s = 0; s < 2; s++) a[s].erase(remove_if(a[s].begin(), a[s].end(), [](S &x) { return x.hp <= 0; }), a[s].end());
          }
          win += a[0].size() > 0 && a[1].empty();
        }
        printf("%12.0f", 100. * win / n);
      }
      puts("");
    }
  }
  return 0;
}

// share of wins with standard error; whole matches are the independent draws
struct Tally {
  vector<pair<int, int>> v;
  void add(int w, int n) { v.push_back({w, n}); }
  double n() {
    double s = 0;
    for (auto &x : v) s += x.second;
    return s;
  }
  double rate() {
    double w = 0;
    for (auto &x : v) w += x.first;
    return w / max(1., n());
  }
  double se() {
    double q = rate(), s = 0;
    for (auto &x : v) s += pow(x.first - q * x.second, 2);
    return sqrt(s) / max(1., n());
  }
};

int main(int c, char **v) {
  if (c < 4) {
    puts("sim units.csv main|race|strat|mix|skill|duel Spiele [Spieler pro Team] [seed=N] [name=wert]");
    return 1;
  }
  Rules r;
  load(v[1], r);
  string w = v[2];
  int n = atoi(v[3]), per = c > 4 ? atoi(v[4]) : 3;
  if (per == 1) r.cap = 40;
  if (per == 2) r.cap = 32;
  r.towerN = per + 1;
  uint64_t seed0 = 1;
  bool det = false;
  for (int k = 5; k < c; k++) {
    string s = v[k];
    auto e = s.find('=');
    string a = s.substr(0, e);
    double x = stod(s.substr(e + 1));
    if (a == "seed")
      seed0 = x;
    else if (a == "detail")
      det = x;
    else if (a == "hill")
      r.hill = x;
    else if (a == "storm")
      r.storm = x;
    else if (a == "decay")
      r.decay = x;
    else if (a == "stormK")
      r.stormK = x;
    else if (a == "wpP")
      r.wpP = x;
    else if (a == "arP")
      r.arP = x;
    else if (a == "wpC")
      r.wpC = x;
    else if (a == "wpG")
      r.wpG = x;
    else if (a == "t5")
      r.tc[5] = x;
    else if (a == "t4")
      r.tc[4] = x;
    else if (a == "t3")
      r.tc[3] = x;
    else if (a == "base")
      for (auto &h : r.baseHp) h *= x;
    else if (a == "siege")
      r.siegeEvery = x;
    else if (a == "item")
      r.item = x;
    else if (a == "aiHero")
      r.aiHero = x;
    else if (a == "itemS")
      r.itemS = x;
    else if (a == "flat") {
      for (int k = 0; k < 5; k++) r.baseHp[k] = x;
    } else if (a == "invul")
      r.invul = x;
    else if (a == "b0")
      r.baseHp[0] = x;
    else if (a == "b1")
      r.baseHp[1] = x;
    else if (a == "b2")
      r.baseHp[2] = x;
    else if (a == "itemA")
      r.itemA = x;
    else if (a == "itemC")
      r.itemC = x;
    else if (a == "itemG")
      r.itemG = x;
    else if (a == "spell")
      r.spell = x;
    else if (a == "towerN")
      r.towerN = x;
    else if (a == "tower")
      r.tower = x;
    else if (a == "heroB")
      r.heroB = x;
    else if (a == "elD")
      r.elDodge = x;
    else if (a == "elL")
      r.elDodgeLvl = x;
    else if (a == "drC")
      r.drChance = x;
    else if (a == "drL")
      r.drChanceLvl = x;
    else if (a == "drB")
      r.drBack = x;
    else {
      fprintf(stderr, "unbekannt: %s\n", a.c_str());
      return 1;
    }
  }
  if (w == "duel") return duel(r, n, seed0);
  Tally rt[NR], st_[NS], ht[16], rs[NR][NS], sk_, ld[3];
  vector<F> ts;
  double fo = 0, T[6] = {0}, lv = 0;
  int Tn[6] = {0}, mx = 0, un = 0;
  vector<Res> out(n);
  vector<vector<int>> RA(n), ST(n);
#pragma omp parallel for schedule(dynamic)
  for (int m = 0; m < n; m++) {
    Rng g;
    g.seed((seed0 << 24) + m);
    int NP = 4 * per;
    vector<int> ra(NP), st(NP);
    vector<F> sk(NP, 1);
    int pm[4] = {0, 1, 2, 3};
    for (int k = 0; k < m % 24; k++) next_permutation(pm, pm + 4);
    for (int i = 0; i < NP; i++) {
      ra[i] = w == "race" ? pm[i / per] : g.i(NR);
      st[i] = w == "strat" ? pm[i / per] : g.i(NS);
      if (w == "mix") st[i] = MIX;
      if (w == "skill" && i / per == m % 4) sk[i] = 1.25f;
    }
    Sim *s = new Sim;
    s->r = r;
    out[m] = s->run(per, ra, st, g.next(), sk);
    delete s;
    RA[m] = ra;
    ST[m] = st;
  }
  for (int m = 0; m < n; m++) {
    Res &z = out[m];
    ts.push_back(z.t);
    un += z.t >= 3000;
    fo += z.first;
    mx = max(mx, z.mx);
    sk_.add(z.win == m % 4, 1);
    const int at[3] = {5, 10, 15};
    for (int k = 0; k < 3; k++)
      if ((int)z.lead.size() >= at[k]) ld[k].add(z.lead[at[k] - 1] == z.win, 1);
    int rw[NR] = {0}, rn[NR] = {0}, sw[NS] = {0}, sn[NS] = {0}, hw[16] = {0}, hn[16] = {0}, xw[NR][NS] = {{0}}, xn[NR][NS] = {{0}};
    for (int i = 0; i < 4 * per; i++) {
      int y = z.win == i / per, a = RA[m][i], b = ST[m][i], h = z.p[i].hero;
      rn[a]++;
      rw[a] += y;
      sn[b]++;
      sw[b] += y;
      hn[h]++;
      hw[h] += y;
      xn[a][b]++;
      xw[a][b] += y;
      lv += z.p[i].lvl;
      for (int k = 1; k < 6; k++)
        if (z.p[i].T[k] > 0) {
          T[k] += z.p[i].T[k];
          Tn[k]++;
        }
    }
    for (int k = 0; k < NR; k++) {
      rt[k].add(rw[k], rn[k]);
      for (int j = 0; j < NS; j++) rs[k][j].add(xw[k][j], xn[k][j]);
    }
    for (int k = 0; k < NS; k++) st_[k].add(sw[k], sn[k]);
    for (int k = 0; k < (int)HT.size(); k++) ht[k].add(hw[k], hn[k]);
  }
  sort(ts.begin(), ts.end());
  printf("%s per=%d n=%d seed=%llu | Laenge %.1f (10%%: %.1f, 90%%: %.1f) offen %.1f%% | erste Kaserne %.1f | Fuehrung 5/10/15: %.0f %.0f %.0f\n", w.c_str(),
         per, n, (unsigned long long)seed0, ts[n / 2] / 60, ts[n / 10] / 60, ts[n * 9 / 10] / 60, 100. * un / n, fo / n / 60, 100 * ld[0].rate(),
         100 * ld[1].rate(), 100 * ld[2].rate());
  printf("  Volk:");
  for (int k = 0; k < NR; k++) printf(" %s %.1f (+-%.1f)", RN[k], 100 * rt[k].rate(), 100 * rt[k].se());
  puts("");
  printf("  Ausgaben:");
  for (int k = 0; k < NS; k++)
    if (st_[k].n() > 0) printf(" %s %.1f (+-%.1f)", SN[k], 100 * st_[k].rate(), 100 * st_[k].se());
  printf(" | Stufen min:");
  for (int k = 1; k < 6; k++) printf(" %.1f(%.0f%%)", T[k] / max(1, Tn[k]) / 60, 100. * Tn[k] / (n * 4 * per));
  printf(" | max Einheiten %d, Heldenstufe %.1f", mx, lv / n / 4 / per);
  if (w == "skill") printf(" | 25%% staerkere Helden gewinnen %.0f%%", 100 * sk_.rate());
  puts("");
  if (det) {
    for (int k = 0; k < NS; k++) {
      double a[8] = {0};
      int N = 0;
      for (int m = 0; m < n; m++)
        for (int i = 0; i < 4 * per; i++)
          if (ST[m][i] == k) {
            P &q = out[m].p[i];
            N++;
            a[0] += q.e5;
            a[1] += q.e10;
            a[2] += q.e15;
            a[3] += (q.out ? q.out_t : out[m].t) / 60;
            a[4] += q.deaths;
            a[5] += q.it6 > 0;
            a[6] += q.it6 / 60;
            a[7] += q.lvl;
          }
      if (N)
        printf("  %-9s Gold bis 5/10/15 min: %.0f %.0f %.0f | Kaserne steht %.1f min | Heldentode %.1f | 6 Gegenstaende %.0f%% nach %.1f min | Stufe %.1f\n",
               SN[k], a[0] / N, a[1] / N, a[2] / N, a[3] / N, a[4] / N, 100 * a[5] / N, a[6] / max(1., a[5]), a[7] / N);
    }
    for (int k = 0; k < NR; k++) {
      printf("  %-11s", RN[k]);
      for (int j = 0; j < NS; j++)
        if (rs[k][j].n() > 0) printf(" %s %.0f", SN[j], 100 * rs[k][j].rate());
      puts("");
    }
    printf("  Helden:");
    for (int k = 0; k < (int)HT.size(); k++) printf(" %s %.1f(+-%.1f)", HT[k].n.c_str(), 100 * ht[k].rate(), 100 * ht[k].se());
    puts("");
  }
}
