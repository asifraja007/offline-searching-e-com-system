export default function Background3D() {
  return (
    <div className="bg-3d" aria-hidden="true">
      <div className="bg-3d__aurora" />
      <div className="bg-3d__noise" />

      <div className="bg-3d__scene">
        <div className="bg-3d__grid-plane" />
        <div className="bg-3d__grid-plane bg-3d__grid-plane--alt" />
      </div>

      <div className="bg-3d__orbs">
        <span className="bg-3d__orb bg-3d__orb--1" />
        <span className="bg-3d__orb bg-3d__orb--2" />
        <span className="bg-3d__orb bg-3d__orb--3" />
        <span className="bg-3d__orb bg-3d__orb--4" />
        <span className="bg-3d__orb bg-3d__orb--5" />
      </div>

      <div className="bg-3d__shapes">
        <div className="bg-3d__shape bg-3d__shape--ring" />
        <div className="bg-3d__shape bg-3d__shape--cube" />
        <div className="bg-3d__shape bg-3d__shape--pyramid" />
        <div className="bg-3d__shape bg-3d__shape--diamond" />
      </div>

      <div className="bg-3d__particles">
        {Array.from({ length: 24 }).map((_, i) => (
          <span key={i} className="bg-3d__particle" style={{ "--i": i }} />
        ))}
      </div>

      <div className="bg-3d__vignette" />
    </div>
  );
}
