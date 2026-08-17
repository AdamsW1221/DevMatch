type Props = { size?: number; className?: string };

export function LoadingSpinner({ size = 40, className = "" }: Props) {
  const r = size / 2 - 4;
  const circumference = 2 * Math.PI * r;
  return (
    <svg
      width={size}
      height={size}
      viewBox={`0 0 ${size} ${size}`}
      className={`animate-spin ${className}`}
      style={{ animationDuration: "1.2s" }}
    >
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#1a2035" strokeWidth="3" />
      <circle
        cx={size / 2} cy={size / 2} r={r}
        fill="none" stroke="#00ff88" strokeWidth="3"
        strokeDasharray={`${circumference * 0.75} ${circumference * 0.25}`}
        strokeLinecap="round"
        style={{ transform: "rotate(-90deg)", transformOrigin: "50% 50%" }}
      />
    </svg>
  );
}
