import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export interface Top3Item {
  rank: number;
  coin: string;
  price: string;
  change: string;
  rvol: string;
}

export interface CandleItem {
  o: number;
  h: number;
  l: number;
  c: number;
}

export interface ReelProps {
  format: "TOP3_COUNTDOWN" | "BREAKING_NEWS" | "PSYCHOLOGY_VS" | "SNIPER_4H" | string;
  durationInFrames: number;
  brand: string;
  handle: string;
  session: string;
  symbol: string;
  cashtag: string;
  price: string;
  change24h: string;
  bias: string;
  rvol: string;
  entryZone: string;
  tp1: string;
  sl: string;
  script: string;
  audioFile: string;
  top3: Top3Item[];
  news: { source: string; headline: string };
  psychology: { hook: string; retail: string; pro: string; verdict: string };
  candles: CandleItem[];
}

export const defaultReelProps: ReelProps = {
  format: "SNIPER_4H",
  durationInFrames: 960,
  brand: "AlphaPulse Insights",
  handle: "@AlphaPulseDesk",
  session: "US & London Overlap",
  symbol: "BTCUSDT",
  cashtag: "$BTC",
  price: "$96,500.00",
  change24h: "+3.42%",
  bias: "BULLISH",
  rvol: "1.85x",
  entryZone: "$95,800 - $96,500",
  tp1: "$99,200.00",
  sl: "$94,900.00",
  script: "Institutional 4H orderflow update.",
  audioFile: "",
  top3: [
    { rank: 1, coin: "SOL", price: "$215.40", change: "+8.2%", rvol: "2.1x" },
    { rank: 2, coin: "ETH", price: "$3,420.00", change: "+4.5%", rvol: "1.7x" },
    { rank: 3, coin: "BTC", price: "$96,500.00", change: "+3.4%", rvol: "1.5x" },
  ],
  news: { source: "CoinDesk", headline: "Institutional Liquidity Surges Into Major Crypto Pairs" },
  psychology: {
    hook: "WHY 95% OF TRADERS LOSE AT 50X",
    retail: "FOMO buys green candles right into 4H supply & gets swept.",
    pro: "Waits for stop sweep + 4H candle close + expanding RVOL.",
    verdict: "Patience transfers margin from retail to disciplined desks.",
  },
  candles: [
    { o: 94, h: 96, l: 93, c: 95.5 },
    { o: 95.5, h: 97, l: 95, c: 96.5 },
  ],
};

const BG = "#05080F";
const CARD = "#0F1522";
const BORDER = "#1E293B";
const GREEN = "#10B981";
const RED = "#F43F5E";
const GOLD = "#F59E0B";
const WHITE = "#F8FAFC";
const MUTED = "#94A3B8";

export const AlphaPulseReel: React.FC<ReelProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const introScale = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const isBull = String(props.bias || "").toUpperCase() === "BULLISH";
  const accent = isBull ? GREEN : RED;
  const progressPct = Math.min(100, (frame / Math.max(1, durationInFrames)) * 100);

  const renderCandles = () => {
    const list = props.candles && props.candles.length > 0 ? props.candles : defaultReelProps.candles;
    const minL = Math.min(...list.map((c) => c.l));
    const maxH = Math.max(...list.map((c) => c.h));
    const span = Math.max(maxH - minL, 1e-6);
    const W = 900;
    const H = 420;
    const step = W / Math.max(list.length, 1);

    return (
      <svg width={W} height={H} style={{ overflow: "visible" }}>
        {list.map((c, idx) => {
          const reveal = interpolate(frame, [idx * 2, idx * 2 + 12], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          const x = idx * step + step * 0.5;
          const yH = H - ((c.h - minL) / span) * (H - 40) - 20;
          const yL = H - ((c.l - minL) / span) * (H - 40) - 20;
          const yO = H - ((c.o - minL) / span) * (H - 40) - 20;
          const yC = H - ((c.c - minL) / span) * (H - 40) - 20;
          const col = c.c >= c.o ? GREEN : RED;
          const bodyTop = Math.min(yO, yC);
          const bodyH = Math.max(6, Math.abs(yC - yO));

          return (
            <g key={idx} opacity={reveal}>
              <line x1={x} y1={yH} x2={x} y2={yL} stroke={col} strokeWidth={4} />
              <rect x={x - step * 0.3} y={bodyTop} width={step * 0.6} height={bodyH} fill={col} rx={4} />
            </g>
          );
        })}
      </svg>
    );
  };

  return (
    <AbsoluteFill style={{ backgroundColor: BG, fontFamily: "Inter, Arial, sans-serif", color: WHITE, padding: 64 }}>
      {/* Audio Tracks: Voiceover + Soft Ambient Bed + Foley SFX */}
      {props.audioFile ? <Audio src={staticFile(props.audioFile)} volume={1.0} /> : null}
      <Audio src={staticFile("sfx/ambient_bed.wav")} volume={0.14} loop />
      <Sequence from={4} durationInFrames={25}>
        <Audio src={staticFile("sfx/impact.wav")} volume={0.35} />
      </Sequence>
      <Sequence from={75} durationInFrames={20}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.28} />
      </Sequence>
      {durationInFrames > 180 ? (
        <Sequence from={durationInFrames - 90} durationInFrames={25}>
          <Audio src={staticFile("sfx/impact.wav")} volume={0.3} />
        </Sequence>
      ) : null}

      {/* Top Brand Bar */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 40 }}>
        <div
          style={{
            backgroundColor: GOLD,
            color: BG,
            fontWeight: 900,
            fontSize: 28,
            padding: "14px 28px",
            borderRadius: 16,
            letterSpacing: 1,
          }}
        >
          {props.brand.toUpperCase()}
        </div>
        <div style={{ color: MUTED, fontSize: 28, fontWeight: 700 }}>{props.session.toUpperCase()}</div>
      </div>

      {/* Main Dynamic Format Body */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column", justifyContent: "center", transform: `scale(${0.92 + 0.08 * introScale})` }}>
        {props.format === "TOP3_COUNTDOWN" ? (
          <div style={{ display: "flex", flexDirection: "column", gap: 32 }}>
            <div style={{ fontSize: 56, fontWeight: 900, lineHeight: 1.15 }}>
              TOP 3 HIGH-VOLUME <span style={{ color: GOLD }}>MOVERS</span>
            </div>
            {(props.top3 || defaultReelProps.top3).map((item, idx) => {
              const s = spring({ frame: Math.max(0, frame - idx * 14), fps, config: { damping: 14 } });
              const pos = String(item.change).startsWith("+");
              return (
                <div
                  key={idx}
                  style={{
                    backgroundColor: CARD,
                    border: `3px solid ${pos ? GREEN : RED}`,
                    borderRadius: 28,
                    padding: "36px 40px",
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    opacity: s,
                    transform: `translateY(${(1 - s) * 40}px)`,
                  }}
                >
                  <div>
                    <div style={{ color: GOLD, fontSize: 26, fontWeight: 800 }}>RANK #{item.rank}</div>
                    <div style={{ fontSize: 54, fontWeight: 900 }}>${item.coin}</div>
                    <div style={{ color: MUTED, fontSize: 28 }}>RVOL: {item.rvol}</div>
                  </div>
                  <div style={{ textAlign: "right" }}>
                    <div style={{ fontSize: 44, fontWeight: 800 }}>{item.price}</div>
                    <div style={{ fontSize: 42, fontWeight: 900, color: pos ? GREEN : RED }}>{item.change}</div>
                  </div>
                </div>
              );
            })}
          </div>
        ) : props.format === "BREAKING_NEWS" ? (
          <div style={{ display: "flex", flexDirection: "column", gap: 36 }}>
            <div style={{ display: "inline-block", alignSelf: "flex-start", backgroundColor: RED, color: WHITE, fontSize: 30, fontWeight: 900, padding: "12px 26px", borderRadius: 14 }}>
              BREAKING CATALYST • {(props.news?.source || "TAPE").toUpperCase()}
            </div>
            <div style={{ backgroundColor: CARD, border: `3px solid ${GOLD}`, borderRadius: 28, padding: 48, fontSize: 52, fontWeight: 900, lineHeight: 1.25 }}>
              {props.news?.headline || defaultReelProps.news.headline}
            </div>
            <div style={{ backgroundColor: CARD, border: `2px solid ${accent}`, borderRadius: 24, padding: 36, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <div style={{ color: MUTED, fontSize: 26 }}>LIVE IMPACT PAIR</div>
                <div style={{ fontSize: 52, fontWeight: 900 }}>{props.cashtag} {props.price}</div>
              </div>
              <div style={{ fontSize: 48, fontWeight: 900, color: accent }}>{props.change24h}</div>
            </div>
            <div style={{ display: "flex", gap: 24 }}>
              <div style={{ flex: 1, backgroundColor: "#0B221B", border: `2px solid ${GREEN}`, borderRadius: 22, padding: 28 }}>
                <div style={{ color: GREEN, fontSize: 24, fontWeight: 800 }}>KEY TARGET</div>
                <div style={{ fontSize: 40, fontWeight: 900 }}>{props.tp1}</div>
              </div>
              <div style={{ flex: 1, backgroundColor: "#231017", border: `2px solid ${RED}`, borderRadius: 22, padding: 28 }}>
                <div style={{ color: RED, fontSize: 24, fontWeight: 800 }}>INVALIDATION</div>
                <div style={{ fontSize: 40, fontWeight: 900 }}>{props.sl}</div>
              </div>
            </div>
          </div>
        ) : props.format === "PSYCHOLOGY_VS" ? (
          <div style={{ display: "flex", flexDirection: "column", gap: 34 }}>
            <div style={{ fontSize: 54, fontWeight: 900, color: GOLD, lineHeight: 1.15 }}>
              {props.psychology?.hook || defaultReelProps.psychology.hook}
            </div>
            <div style={{ backgroundColor: "#231017", border: `3px solid ${RED}`, borderRadius: 28, padding: 42 }}>
              <div style={{ color: RED, fontSize: 30, fontWeight: 900, marginBottom: 14 }}>RETAIL 50X TRAP</div>
              <div style={{ fontSize: 40, fontWeight: 700, lineHeight: 1.35 }}>
                {props.psychology?.retail || defaultReelProps.psychology.retail}
              </div>
            </div>
            <div style={{ backgroundColor: "#0B221B", border: `3px solid ${GREEN}`, borderRadius: 28, padding: 42 }}>
              <div style={{ color: GREEN, fontSize: 30, fontWeight: 900, marginBottom: 14 }}>INSTITUTIONAL DESK</div>
              <div style={{ fontSize: 40, fontWeight: 700, lineHeight: 1.35 }}>
                {props.psychology?.pro || defaultReelProps.psychology.pro}
              </div>
            </div>
            <div style={{ backgroundColor: CARD, border: `2px solid ${BORDER}`, borderRadius: 22, padding: 32, color: GOLD, fontSize: 34, fontWeight: 800, textAlign: "center" }}>
              {props.psychology?.verdict || defaultReelProps.psychology.verdict}
            </div>
          </div>
        ) : (
          /* SNIPER_4H Default */
          <div style={{ display: "flex", flexDirection: "column", gap: 32 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
              <div>
                <div style={{ color: GOLD, fontSize: 28, fontWeight: 800 }}>4H ORDERFLOW SNIPER</div>
                <div style={{ fontSize: 66, fontWeight: 900 }}>{props.cashtag} {props.price}</div>
              </div>
              <div style={{ fontSize: 48, fontWeight: 900, color: accent }}>{props.change24h}</div>
            </div>

            <div style={{ backgroundColor: CARD, border: `2px solid ${BORDER}`, borderRadius: 28, padding: 36, display: "flex", justifyContent: "center" }}>
              {renderCandles()}
            </div>

            <div style={{ display: "flex", gap: 20 }}>
              <div style={{ flex: 1, backgroundColor: CARD, border: `2px solid ${GOLD}`, borderRadius: 22, padding: 26 }}>
                <div style={{ color: MUTED, fontSize: 22, fontWeight: 700 }}>ENTRY ZONE</div>
                <div style={{ fontSize: 30, fontWeight: 900, marginTop: 6 }}>{props.entryZone}</div>
              </div>
              <div style={{ flex: 1, backgroundColor: CARD, border: `2px solid ${BORDER}`, borderRadius: 22, padding: 26 }}>
                <div style={{ color: MUTED, fontSize: 22, fontWeight: 700 }}>RVOL / BIAS</div>
                <div style={{ fontSize: 32, fontWeight: 900, color: accent, marginTop: 6 }}>{props.rvol} • {props.bias}</div>
              </div>
            </div>

            <div style={{ display: "flex", gap: 20 }}>
              <div style={{ flex: 1, backgroundColor: "#0B221B", border: `2px solid ${GREEN}`, borderRadius: 22, padding: 26 }}>
                <div style={{ color: GREEN, fontSize: 24, fontWeight: 800 }}>TARGET (TP1)</div>
                <div style={{ fontSize: 40, fontWeight: 900, marginTop: 6 }}>{props.tp1}</div>
              </div>
              <div style={{ flex: 1, backgroundColor: "#231017", border: `2px solid ${RED}`, borderRadius: 22, padding: 26 }}>
                <div style={{ color: RED, fontSize: 24, fontWeight: 800 }}>STOP LOSS</div>
                <div style={{ fontSize: 40, fontWeight: 900, marginTop: 6 }}>{props.sl}</div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Bottom Footer + Progress Bar */}
      <div style={{ marginTop: 40 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 18 }}>
          <div style={{ fontSize: 30, fontWeight: 800, color: GOLD }}>{props.handle}</div>
          <div style={{ fontSize: 26, fontWeight: 700, color: MUTED }}>SWEEP • 4H CLOSE • RVOL</div>
        </div>
        <div style={{ width: "100%", height: 12, backgroundColor: "#1E293B", borderRadius: 8, overflow: "hidden" }}>
          <div style={{ width: `${progressPct}%`, height: "100%", backgroundColor: accent }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
