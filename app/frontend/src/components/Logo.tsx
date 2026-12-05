// The amaply logo is only the word with a gradient and a soft shadow (see .logo in styles.css).
export default function Logo({ size }: { size?: string }) {
  return (
    <span className="logo" style={size ? { fontSize: size } : undefined} aria-label="amaply">
      amaply
    </span>
  );
}
