/* Crypto payment configuration and on-chain verification (no third-party processor).
 *
 * Coins: USDT + USDC (BEP20 tokens on BNB Smart Chain), BNB (native, BEP20 network),
 * and BTC. No API keys are required:
 *   - BSC: public JSON-RPC (eth_getLogs for tokens, full-block scan for native BNB)
 *   - BTC: mempool.space with blockstream.info fallback
 *   - Rates: Coinbase spot with Binance / mempool.space fallbacks
 *
 * Each order gets a unique exact amount (a small random tag below one cent /
 * fraction of a coin) bound to the buyer's Machine ID in an ECDSA-signed order
 * token (RRO1.). The server never stores orders: the token is the order.
 */
'use strict';

const crypto = require('node:crypto');

const PRICE_USD = 21;
const QUOTE_TTL = 30 * 60;       // seconds the quoted amount/rate stays highlighted
const GRACE_TTL = 60 * 60;       // extra seconds we still detect a payment sent near expiry
const TOKEN_PREFIX = 'RRO1';
const BSC_CONFIRMATIONS = 3;
const BTC_CONFIRMATIONS = 1;
const BNB_SCAN_BLOCKS = 25;

/* Deposit wallets. Public values only. Environment variables override these. */
const WALLETS = {
  bep20: (process.env.CRYPTO_BEP20_ADDRESS || 'REPLACE_WITH_BEP20_ADDRESS').trim(),
  btc: (process.env.CRYPTO_BTC_ADDRESS || '').trim()
};

const BSC_RPCS = [
  'https://bsc-rpc.publicnode.com',
  'https://bsc-dataseed.binance.org',
  'https://1rpc.io/bnb'
];

const BTC_APIS = ['https://mempool.space/api', 'https://blockstream.info/api'];

const TRANSFER_TOPIC = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef';

const COINS = {
  usdt: {
    id: 'usdt', symbol: 'USDT', name: 'USDT', network: 'BNB Smart Chain (BEP20)', shortNetwork: 'BEP20',
    chain: 'bsc', kind: 'token', contract: '0x55d398326f99059fF775485246999027B3197955',
    contractLower: '0x55d398326f99059ff775485246999027b3197955',
    decimals: 18, confirmations: BSC_CONFIRMATIONS
  },
  usdc: {
    id: 'usdc', symbol: 'USDC', name: 'USDC', network: 'BNB Smart Chain (BEP20)', shortNetwork: 'BEP20',
    chain: 'bsc', kind: 'token', contract: '0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d',
    contractLower: '0x8ac76a51cc950d9822d68b83fe1ad97b32cd580d',
    decimals: 18, confirmations: BSC_CONFIRMATIONS
  },
  bnb: {
    id: 'bnb', symbol: 'BNB', name: 'BNB', network: 'BNB Smart Chain (BEP20)', shortNetwork: 'BEP20',
    chain: 'bsc', kind: 'native', contract: null, contractLower: null,
    decimals: 18, confirmations: BSC_CONFIRMATIONS
  },
  btc: {
    id: 'btc', symbol: 'BTC', name: 'Bitcoin', network: 'Bitcoin network', shortNetwork: 'BTC',
    chain: 'btc', kind: 'native', contract: null, contractLower: null,
    decimals: 8, confirmations: BTC_CONFIRMATIONS
  }
};
const COIN_ORDER = ['usdt', 'usdc', 'bnb', 'btc'];

class CryptoError extends Error {
  constructor(code, message, status) {
    super(message);
    this.code = code;
    this.status = status || 400;
  }
}

function isEvmAddress(value) {
  return typeof value === 'string' && /^0x[0-9a-fA-F]{40}$/.test(value) && !/^0x0{40}$/.test(value);
}

function isBtcAddress(value) {
  if (typeof value !== 'string') return false;
  if (/^bc1[02-9ac-hj-np-z]{25,86}$/.test(value)) return true;           // bech32 / bech32m
  if (/^[13][1-9A-HJ-NP-Za-km-z]{25,34}$/.test(value)) return true;     // base58 P2PKH / P2SH
  return false;
}

function walletFor(chain) {
  if (chain === 'bsc') return isEvmAddress(WALLETS.bep20) ? WALLETS.bep20 : '';
  if (chain === 'btc') return isBtcAddress(WALLETS.btc) ? WALLETS.btc : '';
  return '';
}

function isCoinAvailable(coinId) {
  const coin = COINS[coinId];
  if (!coin) return false;
  return Boolean(walletFor(coin.chain));
}

function getPublicCoins() {
  return COIN_ORDER.map((id) => {
    const c = COINS[id];
    return {
      id: c.id,
      symbol: c.symbol,
      name: c.name,
      network: c.network,
      shortNetwork: c.shortNetwork,
      kind: c.kind,
      available: isCoinAvailable(id)
    };
  });
}

function isCheckoutConfigured() {
  return COIN_ORDER.some((id) => isCoinAvailable(id));
}

/* ---------- formatting ---------- */

function toHex(n) {
  return '0x' + BigInt(n).toString(16);
}

function formatUnits(units, decimals) {
  let s = BigInt(units).toString();
  if (decimals <= 0) return s;
  s = s.padStart(decimals + 1, '0');
  const whole = s.slice(0, s.length - decimals);
  const frac = s.slice(s.length - decimals).replace(/0+$/, '');
  return frac ? whole + '.' + frac : whole;
}

function randomInt(min, maxExclusive) {
  return crypto.randomInt(min, maxExclusive);
}

function newOrderId() {
  return crypto.randomBytes(8).toString('hex');
}

/* ---------- network helpers ---------- */

async function fetchJson(url, timeoutMs) {
  const res = await fetch(url, {
    headers: { 'Accept': 'application/json', 'User-Agent': 'RobRunEnhancer/1.0' },
    signal: AbortSignal.timeout(timeoutMs || 6500)
  });
  if (!res.ok) throw new Error('HTTP ' + res.status);
  return res.json();
}

async function getUsdRate(coinId) {
  if (coinId === 'usdt' || coinId === 'usdc') return 1;
  const sources = coinId === 'bnb'
    ? [
        async () => {
          const j = await fetchJson('https://api.coinbase.com/v2/prices/BNB-USD/spot');
          return j && j.data && Number(j.data.amount);
        },
        async () => {
          const j = await fetchJson('https://api.binance.com/api/v3/ticker/price?symbol=BNBUSDT');
          return j && Number(j.price);
        }
      ]
    : [
        async () => {
          const j = await fetchJson('https://api.coinbase.com/v2/prices/BTC-USD/spot');
          return j && j.data && Number(j.data.amount);
        },
        async () => {
          const j = await fetchJson('https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT');
          return j && Number(j.price);
        },
        async () => {
          const j = await fetchJson('https://mempool.space/api/v1/prices');
          return j && Number(j.USD);
        }
      ];
  for (const source of sources) {
    try {
      const rate = await source();
      if (Number.isFinite(rate) && rate > 0) return rate;
    } catch (err) {
      /* try the next source */
    }
  }
  throw new CryptoError('price_unavailable', 'Could not fetch the current ' + COINS[coinId].symbol + ' rate. Please try again in a moment.', 503);
}

async function bscRpc(method, params, opts) {
  const options = opts || {};
  const rpcs = options.rpcs || BSC_RPCS;
  const timeout = options.timeout || 8000;
  let lastErr = null;
  for (const rpc of rpcs) {
    try {
      const res = await fetch(rpc, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ jsonrpc: '2.0', id: 1, method, params }),
        signal: AbortSignal.timeout(timeout)
      });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const json = await res.json();
      if (json.error) throw new Error(json.error.message || 'RPC error');
      return json.result;
    } catch (err) {
      lastErr = err;
    }
  }
  throw lastErr || new Error('BSC RPC unavailable');
}

async function bscBlockNumber() {
  const hex = await bscRpc('eth_blockNumber', [], { timeout: 6000 });
  const n = parseInt(hex, 16);
  if (!Number.isFinite(n) || n <= 0) throw new Error('Bad block number');
  return n;
}

async function btcTipHeight() {
  let lastErr = null;
  for (const base of BTC_APIS) {
    try {
      const res = await fetch(base + '/blocks/tip/height', { signal: AbortSignal.timeout(6000) });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const text = (await res.text()).trim();
      if (!/^\d+$/.test(text)) throw new Error('Bad tip height');
      return Number(text);
    } catch (err) {
      lastErr = err;
    }
  }
  throw lastErr || new Error('BTC tip unavailable');
}

async function btcAddressTxs(address) {
  let lastErr = null;
  for (const base of BTC_APIS) {
    try {
      const j = await fetchJson(base + '/address/' + encodeURIComponent(address) + '/txs', 9000);
      if (!Array.isArray(j)) throw new Error('Bad address response');
      return j;
    } catch (err) {
      lastErr = err;
    }
  }
  throw lastErr || new Error('BTC address lookup unavailable');
}

/* ---------- quote building ---------- */

function buildAmount(coinId, rate) {
  if (coinId === 'usdt' || coinId === 'usdc') {
    /* $21.00 plus a random tag of 0.000001..0.099999 (6 decimals, max +$0.099999). */
    const micro = 21000000n + BigInt(randomInt(1, 100000));
    const units = micro * 10n ** 12n;
    return { units, amt: formatUnits(units, 18) };
  }
  if (coinId === 'bnb') {
    /* floor(21 / rate) at 5 decimals, plus 0.0000001..0.0009999 BNB (max ~$0.46). */
    const scale5 = 100000;
    const base5 = Math.max(1, Math.floor((PRICE_USD / rate) * scale5));
    const total7 = BigInt(base5) * 100n + BigInt(randomInt(1, 10000));
    const units = total7 * 10n ** 11n;
    return { units, amt: formatUnits(units, 18) };
  }
  if (coinId === 'btc') {
    /* floor(21 / rate) in satoshis, plus 1..999 sats (max ~$0.49). */
    const satsBase = Math.max(1, Math.floor((PRICE_USD / rate) * 1e8));
    const units = BigInt(satsBase + randomInt(1, 1000));
    return { units, amt: formatUnits(units, 8) };
  }
  throw new CryptoError('invalid_coin', 'Unsupported coin.', 400);
}

function publicOrder(payload, token) {
  const coin = COINS[payload.coin];
  const out = {
    id: payload.id,
    coin: coin.id,
    symbol: coin.symbol,
    name: coin.name,
    network: coin.network,
    shortNetwork: coin.shortNetwork,
    chain: coin.chain,
    kind: coin.kind,
    contract: coin.contract,
    address: payload.addr,
    amount: payload.amt,
    amount_units: payload.units,
    usd: PRICE_USD,
    rate: Number(payload.rate),
    machine_id: payload.mc,
    created_at: payload.iat,
    expires_at: payload.exp,
    grace_until: payload.grace,
    confirmations_required: coin.confirmations
  };
  if (token) out.token = token;
  return out;
}

async function createOrder(coinId, machineId) {
  const coin = COINS[coinId];
  if (!coin) throw new CryptoError('invalid_coin', 'Choose one of the supported coins.', 400);
  const addr = walletFor(coin.chain);
  if (!addr) {
    const label = coin.chain === 'btc' ? 'Bitcoin' : 'BEP20';
    throw new CryptoError('coin_unavailable', coin.symbol + ' payments are not available right now (' + label + ' deposit address is not configured).', 503);
  }
  const rate = await getUsdRate(coinId);
  const quote = buildAmount(coinId, rate);
  let start;
  try {
    start = coin.chain === 'bsc' ? await bscBlockNumber() : await btcTipHeight();
  } catch (err) {
    throw new CryptoError('chain_unavailable', 'Could not reach the ' + (coin.chain === 'bsc' ? 'BNB Smart Chain' : 'Bitcoin') + ' network right now. Please try again in a moment.', 503);
  }
  const now = Math.floor(Date.now() / 1000);
  const payload = {
    v: 1,
    id: newOrderId(),
    coin: coin.id,
    mc: machineId,
    amt: quote.amt,
    units: quote.units.toString(),
    rate: String(Math.round(rate * 1e8) / 1e8),
    addr: addr,
    iat: now,
    exp: now + QUOTE_TTL,
    grace: now + QUOTE_TTL + GRACE_TTL,
    start: start
  };
  const token = require('./_common').signJsonToken(TOKEN_PREFIX, payload);
  return publicOrder(payload, token);
}

function validateOrderPayload(payload) {
  if (!payload || typeof payload !== 'object' || Array.isArray(payload)) return false;
  if (payload.v !== 1) return false;
  const coin = COINS[payload.coin];
  if (!coin) return false;
  if (typeof payload.id !== 'string' || !/^[0-9a-f]{16}$/.test(payload.id)) return false;
  if (typeof payload.mc !== 'string' || !/^[0-9A-Z]{4}(-[0-9A-Z]{4}){3}$/.test(payload.mc)) return false;
  if (typeof payload.units !== 'string' || !/^[1-9][0-9]{0,40}$/.test(payload.units)) return false;
  if (payload.amt !== formatUnits(payload.units, coin.decimals)) return false;
  const addrOk = coin.chain === 'bsc' ? isEvmAddress(payload.addr) : isBtcAddress(payload.addr);
  if (!addrOk) return false;
  if (typeof payload.rate !== 'string' || !Number.isFinite(Number(payload.rate)) || Number(payload.rate) <= 0) return false;
  for (const key of ['iat', 'exp', 'grace']) {
    if (!Number.isInteger(payload[key]) || payload[key] < 1700000000) return false;
  }
  if (!(payload.iat < payload.exp && payload.exp < payload.grace)) return false;
  if (!Number.isInteger(payload.start) || payload.start < 0) return false;
  return true;
}

/* ---------- BSC: BEP20 token transfers (eth_getLogs) ---------- */

function addressTopic(address) {
  return '0x' + address.slice(2).toLowerCase().padStart(64, '0');
}

async function tokenLogs(coin, address, fromBlock, toBlock) {
  const filter = {
    fromBlock: toHex(fromBlock),
    toBlock: toHex(toBlock),
    address: coin.contractLower,
    topics: [TRANSFER_TOPIC, null, addressTopic(address)]
  };
  try {
    const logs = await bscRpc('eth_getLogs', [filter], {
      rpcs: ['https://bsc-rpc.publicnode.com'],
      timeout: 9000
    });
    return Array.isArray(logs) ? logs : [];
  } catch (err) {
    /* Fallbacks cap eth_getLogs ranges at ~50 blocks; walk the newest windows. */
    const fallbacks = ['https://1rpc.io/bnb', 'https://bsc.blockrazor.xyz', 'https://bsc-dataseed.binance.org'];
    const span = toBlock - fromBlock + 1;
    if (span <= 45) {
      return await bscRpc('eth_getLogs', [filter], { rpcs: fallbacks, timeout: 7000 });
    }
    let hi = toBlock;
    const floor = Math.max(fromBlock, toBlock - 45 * 10 + 1);
    while (hi >= floor) {
      const lo = Math.max(floor, hi - 44);
      const logs = await bscRpc('eth_getLogs', [{ ...filter, fromBlock: toHex(lo), toBlock: toHex(hi) }], { rpcs: fallbacks, timeout: 7000 });
      if (Array.isArray(logs) && logs.length) return logs;
      hi = lo - 1;
    }
    return [];
  }
}

async function checkTokenPayment(coin, payload) {
  const latest = await bscBlockNumber();
  const from = payload.start;
  if (latest < from) return { found: null, confirmations: 0 };
  const logs = await tokenLogs(coin, payload.addr, from, latest);
  const want = BigInt(payload.units);
  let match = null;
  for (const log of logs) {
    if (!log || !log.transactionHash || !log.data) continue;
    if (typeof log.data !== 'string' || !/^0x[0-9a-fA-F]+$/.test(log.data)) continue;
    let value;
    try {
      value = BigInt(log.data);
    } catch (err) {
      continue;
    }
    if (value !== want) continue;
    const block = parseInt(log.blockNumber, 16);
    if (!Number.isFinite(block) || block < from) continue;
    if (!match || block < match.block) {
      match = { txid: String(log.transactionHash).toLowerCase(), block };
    }
  }
  if (!match) return { found: null, confirmations: 0 };
  const confirmations = Math.max(0, latest - match.block + 1);
  return { found: match, confirmations };
}

/* ---------- BSC: native BNB (full block scan with cursor) ---------- */

async function getBlocksBatch(blockNumbers) {
  const body = blockNumbers.map((n, i) => ({
    jsonrpc: '2.0', id: i + 1, method: 'eth_getBlockByNumber', params: [toHex(n), true]
  }));
  let lastErr = null;
  for (const rpc of ['https://bsc-rpc.publicnode.com', 'https://bsc-dataseed.binance.org', 'https://1rpc.io/bnb']) {
    try {
      const res = await fetch(rpc, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
        signal: AbortSignal.timeout(9000)
      });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const arr = await res.json();
      if (!Array.isArray(arr)) throw new Error('Bad batch response');
      const byId = new Map();
      for (const item of arr) {
        if (item && item.result) byId.set(item.id, item.result);
      }
      const blocks = [];
      for (let i = 1; i <= blockNumbers.length; i += 1) {
        const b = byId.get(i);
        if (b) blocks.push(b);
      }
      if (blocks.length !== blockNumbers.length) throw new Error('Incomplete batch (' + blocks.length + '/' + blockNumbers.length + ')');
      return blocks;
    } catch (err) {
      lastErr = err;
    }
  }
  throw lastErr || new Error('BSC batch unavailable');
}

function findNativeMatch(blocks, addrLower, want) {
  for (const block of blocks) {
    if (!block || !Array.isArray(block.transactions)) continue;
    const blockNum = parseInt(block.number, 16);
    for (const tx of block.transactions) {
      if (!tx || typeof tx !== 'object' || typeof tx.to !== 'string') continue;
      if (tx.to.toLowerCase() !== addrLower) continue;
      if (typeof tx.value !== 'string' || !/^0x[0-9a-fA-F]+$/.test(tx.value)) continue;
      let value;
      try {
        value = BigInt(tx.value);
      } catch (err) {
        continue;
      }
      if (value !== want) continue;
      if (typeof tx.hash !== 'string' || !/^0x[0-9a-fA-F]{64}$/.test(tx.hash)) continue;
      return { txid: tx.hash.toLowerCase(), block: blockNum };
    }
  }
  return null;
}

async function checkBnbPayment(payload, opts) {
  const latest = await bscBlockNumber();
  const want = BigInt(payload.units);
  const addrLower = payload.addr.toLowerCase();

  async function confirmationsFor(txid) {
    const tx = await bscRpc('eth_getTransactionByHash', [txid], { timeout: 7000 });
    if (!tx || !tx.blockNumber) return { txid, block: 0, confirmations: 0 };
    if (typeof tx.to !== 'string' || tx.to.toLowerCase() !== addrLower) return null;
    if (typeof tx.value !== 'string' || BigInt(tx.value) !== want) return null;
    const block = parseInt(tx.blockNumber, 16);
    return { txid, block, confirmations: Math.max(0, latest - block + 1) };
  }

  if (typeof opts.tx === 'string' && /^0x[0-9a-fA-F]{64}$/.test(opts.tx)) {
    try {
      const known = await confirmationsFor(opts.tx.toLowerCase());
      if (known) {
        return {
          found: { txid: known.txid, block: known.block },
          confirmations: known.confirmations,
          next_cursor: latest + 1,
          history_next: null
        };
      }
    } catch (err) {
      /* fall through to the block scan */
    }
  }

  const start = payload.start;
  let lo;
  let hi;
  let nextCursor = latest + 1;
  let historyNext = null;
  let scan = false;
  let more = false;

  if (Number.isInteger(opts.history) && opts.history >= start) {
    hi = Math.min(opts.history, latest);
    lo = Math.max(start, hi - BNB_SCAN_BLOCKS + 1);
    historyNext = lo - 1 >= start ? lo - 1 : null;
    scan = hi >= lo;
    nextCursor = opts.cursor === undefined || opts.cursor === null ? latest + 1 : null;
  } else if (Number.isInteger(opts.cursor) && opts.cursor >= start) {
    lo = opts.cursor;
    if (lo > latest) {
      scan = false;
      nextCursor = latest + 1;
    } else {
      hi = Math.min(latest, lo + BNB_SCAN_BLOCKS - 1);
      scan = true;
      nextCursor = hi + 1;
      more = hi < latest;
    }
  } else {
    hi = latest;
    lo = Math.max(start, latest - BNB_SCAN_BLOCKS + 1);
    scan = hi >= lo;
    nextCursor = latest + 1;
    if (lo > start) historyNext = lo - 1;
  }

  let found = null;
  if (scan) {
    const numbers = [];
    for (let n = lo; n <= hi && numbers.length < BNB_SCAN_BLOCKS; n += 1) numbers.push(n);
    if (numbers.length) {
      const blocks = await getBlocksBatch(numbers);
      found = findNativeMatch(blocks, addrLower, want);
    }
  }
  let confirmations = 0;
  if (found) confirmations = Math.max(0, latest - found.block + 1);
  return { found, confirmations, next_cursor: nextCursor, history_next: historyNext, more };
}

/* ---------- BTC ---------- */

async function checkBtcPayment(payload) {
  const [tip, txs] = await Promise.all([btcTipHeight(), btcAddressTxs(payload.addr)]);
  const want = BigInt(payload.units);
  const start = payload.start;
  let bestPending = null;
  let confirmed = null;
  for (const tx of txs) {
    if (!tx || typeof tx.txid !== 'string' || !Array.isArray(tx.vout)) continue;
    let received = 0n;
    let matchesAddress = false;
    for (const out of tx.vout) {
      if (!out || typeof out.value !== 'number') continue;
      if (out.scriptpubkey_address !== payload.addr) continue;
      matchesAddress = true;
      received += BigInt(out.value);
    }
    if (!matchesAddress || received !== want) continue;
    const status = tx.status || {};
    if (status.confirmed && Number.isInteger(status.block_height)) {
      if (status.block_height < start) continue;
      const conf = Math.max(0, tip - status.block_height + 1);
      if (conf >= BTC_CONFIRMATIONS) {
        if (!confirmed || status.block_height < confirmed.block) {
          confirmed = { txid: tx.txid.toLowerCase(), block: status.block_height, confirmations: conf };
        }
      } else if (!bestPending || status.block_height < bestPending.block) {
        bestPending = { txid: tx.txid.toLowerCase(), block: status.block_height, confirmations: conf };
      }
    } else if (!bestPending) {
      bestPending = { txid: tx.txid.toLowerCase(), block: 0, confirmations: 0 };
    }
  }
  const found = confirmed || bestPending;
  return { found: found ? { txid: found.txid, block: found.block } : null, confirmations: found ? found.confirmations : 0 };
}

/* ---------- unified status check ---------- */

function txReference(coin, txid) {
  const short = txid.replace(/^0x/i, '').slice(0, 16);
  return (coin.chain === 'bsc' ? 'bsc:0x' : 'btc:') + short;
}

async function checkOrder(payload, opts) {
  const options = opts || {};
  const coin = COINS[payload.coin];
  const now = Math.floor(Date.now() / 1000);
  const base = {
    order: publicOrder(payload),
    quote_expired: now > payload.exp,
    expired: now > payload.grace
  };
  if (base.expired) {
    return { ...base, state: 'expired', confirmations: 0, required: coin.confirmations };
  }

  let result;
  try {
    if (coin.chain === 'bsc' && coin.kind === 'token') {
      result = await checkTokenPayment(coin, payload);
    } else if (coin.chain === 'bsc' && coin.kind === 'native') {
      result = await checkBnbPayment(payload, options);
    } else {
      result = await checkBtcPayment(payload);
    }
  } catch (err) {
    throw new CryptoError('verification_unavailable', 'Could not reach the blockchain explorer right now. Retrying…', 502);
  }

  const out = {
    ...base,
    confirmations: result.confirmations || 0,
    required: coin.confirmations
  };
  if (result.next_cursor !== undefined && result.next_cursor !== null) out.next_cursor = result.next_cursor;
  if (result.history_next) out.history_next = result.history_next;
  if (result.more) out.more = true;
  if (!result.found) {
    out.state = 'waiting';
    return out;
  }
  out.txid = result.found.txid;
  if (result.confirmations >= coin.confirmations) {
    out.state = 'confirmed';
    out.tx_ref = txReference(coin, result.found.txid);
  } else {
    out.state = 'pending';
  }
  return out;
}

module.exports = {
  PRICE_USD,
  QUOTE_TTL,
  GRACE_TTL,
  TOKEN_PREFIX,
  COINS,
  COIN_ORDER,
  CryptoError,
  getPublicCoins,
  isCheckoutConfigured,
  createOrder,
  validateOrderPayload,
  checkOrder
};
