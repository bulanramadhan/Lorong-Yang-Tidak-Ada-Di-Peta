import { AbsoluteFill, Composition, registerRoot, useCurrentFrame } from "raea";

function Hello() {
  const frame = useCurrentFrame();
  const opacity = Math.min(1, frame / 8);
  return (
    <AbsoluteFill style={{ background: "#111827", color: "#f9fafb", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 64, opacity }}>
      RAEA COLAB SMOKE
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="hello" component={Hello} width={640} height={360} fps={24} durationInFrames={24} />);
