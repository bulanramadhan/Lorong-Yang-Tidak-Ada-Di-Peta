import { AbsoluteFill, Composition, registerRoot } from "raea";
import { Sphere } from "raea/3d";
import { StandardMaterial } from "raea/pbr";
import { Mesh3d } from "raea/mesh";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

function Cube() {
  return (
    <AbsoluteFill>
      <Camera3d transform={Transform.fromXyz(0, 1.2, 5).lookingAt([0, 0.4, 0])} projection={{ Perspective: { fov: (45 * Math.PI) / 180 } }} />
      <AmbientLight />
      <DirectionalLight transform={Transform.fromXyz(3, 5, 4).lookingAt([0, 0, 0])} illuminance={9000} />
      <Mesh3d transform={Transform.fromXyz(0, 0.5, 0)}>
        <Sphere radius={0.9} />
        <StandardMaterial base_color="#b8c7dc" perceptual_roughness={0.45} />
      </Mesh3d>
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="cube" component={Cube} width={640} height={360} fps={24} durationInFrames={24} />);
