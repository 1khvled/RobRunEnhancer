# Roulette mini-game — static analysis (build `27672270`)

Question: is the roulette outcome computed client-side (game-side), and can "luck" be controlled from the client so the player always wins?

**Answer (short): no.** In this client build the roulette logic is a thin UI over the network replication framework. The client sends *bet / cancel commands* as `met` objects through a live `pfg` connection, and renders *server-replicated* values (`jjh<T>` / `jjf<T>` primitives inside a `brq` composite data provider). No roulette class calls any random-number API. Changing client memory or the wheel animation only changes what is drawn locally; it cannot change the outcome or payout computed by the server.

All names below are obfuscated runtime names from `dump_27672270/dump.cs` (RVA relative to `GameAssembly.dll` base `0x180000000`).

## 1. Class map

| Role | Runtime class | Notes |
| --- | --- | --- |
| Replicated table/round data | `brq : jja` (TDI 5057) | `jja` implements `ICompositeDataProvider<IData>` (`Framework.Replication.Provider.Data`). Fields: `+0x20 iscx` (`xlg`), `+0x28 iscd` (`jma<xle,brf>`), `+0x30 isce` (`jjf` = replicated int), `+0x38 iscy` (`jjh<xlv>`), `+0x40 isci` (`jjh<long>`) |
| Roulette data model | `ybd` (TDI 3553) | Wraps `brq ytov`; `+0x18 ytoa` (`Dictionary<int, HashSet<xle>>`), `+0x20 ytoz` (`yzp<xlv>`), `+0x28 ytol` (`yzp<long>`), `+0x30 ytor` (`yzp<int>`). Ctor `0x40DCF20` wraps `brq+0x38`, `brq+0x40`, `brq+0x30` into observable `yzp<T>` |
| Replication primitives | `jjh<T>` (iface), `jjf : jmi<int>`, `jjr<T>`, `jjk<TKey,TValue>`, `yzp<T>` | `jjh<T>`: `xaxd()` get, `xaxe(T)` set, property `aalu`; serialized via `ewwo` / `ewwk` (binary streams) |
| Bet commands | `mew : jja, met, jjz` (TDI 36787) → `icf` (TDI 4612), `ifg` (TDI 4617) | `met : jjz` is the command marker interface. `icf(int, xle, xli)`, `ifg(int, xle)` are new-ed by `nvr` and handed to the connection |
| Roulette UI controller | `nvr : vrz` (TDI 10778) | Async flows `nvr.nva` (`dkgk`), `nvr.nvz` (`dkgo`), `nvr.nvl` (`dkgr`) build `icf`/`ifg` |
| Validation / packing helpers | `aw` (static, TDI 242) | `qjg(int, ybd, xle, xli, int)`, `qff(ytq, in Span<int>)`, `qfk`, `qfm`, span pack/unpack; const `effs = 5`; no RNG |
| Wheel/ball presenter | `nbf : vrz` (TDI 10762) | `xkzw()` @ `0x140EA50` reads the replicated values and calls `nbc.domz` |
| Wheel animator | `nbc : MonoBehaviour` (TDI 10761) | `domz(int s, int g)` @ `0x140C4E0`: `val = bhdb[s]`, target angle = `val / bhdb.Count * 360.0f`, sets `bhde.localRotation`, `Animator.SetInteger(bhdd, g)`, `SetTrigger(bhdx)` |
| Table presenter | `nbg : ndp` (TDI 10741) | `(int, ybd, vbu)`; creates/owns `nbf`, `nbs`, ... |
| Presenters / bet entries | `nvx`, `nvj`, `nvm`, `nvk`, `nvu`, `nvh`, `nvt`, `nvc`, `nvy`, `nbs`, `nbv`, `nbh`, `nbe`, `nbm`, `nbq`, `nim/niq/nij` | Consumer-only UI; `nbv` animates bet sums, `nbh` bets header, `nbi` plays sound events |
| Replicated entity store | `zxl` (`BattleEntitiesModel`, TDI 6562) | Slot 48 `xwye(int s, brq g, vbu x)` @ `0xCD5040`: new `ybd(brq)`, new `nbg(id, ybd, vbu)`, stores in `Dictionary<int,ndj> ilff` (`+0x58`), notifies `eqj.xskh(int, ybd)` (`WorldEntitiesModel` `+0xD8`) |

## 2. What the client sends (client → server)

`nvr.nva.MoveNext` @ `0x1418060` (bet flow, `dkgk(xle)`):

1. `aw.qjg(tableId, ybd, xle, xli, int)` validates the bet; if it fails the async method raises a UI event `tpm.esqf(pwq.vduc)` and shows a toast `tpf.esqd(text, …)`.
2. On success it allocates `icf(int, xle, xli)`, obtains a `pfg` end-point from `pcm` (virtual dispatch through `0x180001ef0` / `0x180003110`) and sends the command object.

`nvr.nvz.MoveNext` @ `0x1422090` (`dkgo()`) and `nvr.nvl.MoveNext` @ `0x141CDA0` (`dkgr(xle)`) follow the same shape: validate (`aw.qjg` / `aw.qff` + `ybd.xxsc`), allocate `ifg(int, xle)`, dispatch through the `pcm` → `pfg` virtual call; on failure raise `tpm.esqf(pwq)` and `tpf.esqd`.

Transport interfaces:

- `pcm` (TDI 12498) exposes three `pfg` channels: `djoz()`, `djol()`, `djor()`; implemented by `pfb : pcm, vrz` (three `pfg` fields, built from `mbu`/`mbd` connections, `INow`, `pfk`, `pcx`).
- `pfg` (TDI 12501): `IAwaiter<IEither<mvq,mvq>> djoh(met)` (slot 0, request/response), `void djop(met)` (slot 1, fire-and-forget), plus queue/state members.
- `pfy : pfs, pfg` (TDI 12505) is the concrete connection. `pfy.djop(met)` @ `0x3A4B4F0`: checks connection state (`[rbx+0x40]+0x39`), passes `met` to the wire/queue object `meu` (`+0x20`) via generic interface dispatch and notifies its `pfd` (`+0x38`). `pfy.djoh(met)` @ `0x3A4B370` is an async state machine (`pfy.pfe`) returning `IAwaiter<IEither<mvq,mvq>>`.
- `mew` (base of `icf`/`ifg`) already implements `jja` (composite data provider) and `met`; the same `jja` composition is used on the wire by `tpm`/`pfb`/`pfy`.

So every roulette interaction (place bet, cancel/chip change) is a **network command**, not a local game-state mutation.

## 3. What the client receives (server → client)

- `zxl.xwye(int id, brq data, vbu ctx)` is a generated replication handler (one of dozens of `Slot:` handlers on `zxl`, called by the replication/netcode layer through its interface table; no direct managed call site exists). It creates the client model `ybd` from the incoming `brq` composite provider plus presenter `nbg`, registers the entity and notifies `WorldEntitiesModel` (`eqj.xskh`).
- `ybd`'s constructor (`0x40DCF20`) does not compute any value: it only wraps `brq+0x38` (`jjh<xlv>`), `brq+0x40` (`jjh<long>`), `brq+0x30` (`jjf : jmi<int>`) in `yzp<T>` observable wrappers.
- `nbf.xkzw()` @ `0x140EA50` (wheel presenter tick) reads those replicated values:
  - re-reads `ybd+0x20` (`ytoz`, `yzp<xlv>`), compares it against the cached value at `nbf+0x40` (`zt.gsxy`) and, only when it also equals the current object from `gfv.gzbp()` (`zt.lox`), drives the wheel;
  - reads `ybd+0x28` (`ytol`, long) and `ybd+0x30` (`ytor`, int);
  - computes `g = (ytol / bhdo + ytor) % nbc.bhdi` (`bhdo` = sum of `xlv.ybee` over the global `jff<xlv>` definition list, summed in the `nbf` constructor, `bhdi` = pocket count);
  - calls `nbc.domz(ytor, g)`: `List<int>.IndexOf(ytor)` finds the winning number's slot in `bhdb` (the wheel's pocket list), target angle = `slot / bhdb.Count * 360.0f`, the delta is applied to `localRotation`, then `Animator.SetInteger(bhdd, g)` and `SetTrigger(bhdx)` fire. `g` only selects the spin animation variant; the landing pocket is fixed by `ytor`.

The wheel/ball animation is therefore a **pure, deterministic function of replicated fields**. Nothing in the roulette path rolls a number locally.

## 4. No client-side RNG in the roulette path

A full cross-reference scan of the binary was run for callers of:

- `UnityEngine.Random`: `InitState`, `get_state`, `set_state`, `Range(float)`, `Range(int)`, `value`;
- `System.Random`: `Next()`, `Next(int)`, `Next(int,int)`, `Sample`, `NextDouble`, `ctor()`, `ctor(int)`;
- game/framework RNG helpers: `bd.qlo`, `bd.qlk`, `xsw.djh`, `ll.xne`, `ll.gsdr`, `ll.zhd`, `ll.db`, `ll.dgn`, `ll.gsdk`, `ll.idc`, `ll.gsdu`.

None of the roulette classes (`nvr`, `aw`, `nbg`, `nbf`, `nbc`, `nbv`, `nvk`, `nvj`, `nvm`, `nvx`, `nvu`, `nvh`, `nvt`, `nvc`, `nvy`, `nbs`, `nbh`, `ybd`, `brq`, `zxl`) appears among the callers. The nearest hits are unrelated features: `nhi` (camera / post-processing FX presenters), `kth` (NPC dialogue condition evaluator), `kqi`/`kqb` (unrelated scene MonoBehaviours).

## 5. Asset / string corroboration

Localization strings and assets found earlier in the build contain only the roulette UI vocabulary ("Roulette", "Play", "Exchange", "Chips", "Place Bet", "Cancel Bet", "Total Bet", "Bets ({0} to {1})", "Buy Chips", "Sell Chips", "Winners", "wins {0} in roulette"), prefabs `RouletteChip_01..05`, `KeyboardMouseRouletteUi`, `TouchRouletteUi`, and `NotificationRouletteWinners.anim`. There are no client-side probability / odds / RNG assets or strings.

## 6. Conclusion and limits

- **Server-authoritative.** The client validates bet input for UX, sends the bet/cancel as `met` commands over the network, and only renders whatever the server replicates into the `brq` composite provider. The wheel position, spin result and winners are driven by those replicated values.
- **"Luck" cannot be controlled from the client.** Memory edits to `ytor` / `ytol` / `ytoz`, patching `nbc.domz`, or forcing the animation to land on a pocket would only change the local display; the server's accounting and payout are unchanged. An "always win" would require a server-side flaw (not present in the client; the server binary is not part of the install and was not analysed).
- **Scope of proof.** This is static analysis of the 27672270 client plus the RNG cross-reference scan; the server is a black box. The conclusion is that nothing in the client computes or influences roulette outcomes.
