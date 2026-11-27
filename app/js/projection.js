// Küresel Lambert konik konform; src/turkciv/geo/projection.py ile aynı. Çıktı dünya km (origin çıkarılmış, y aşağı).

const R = 6371.0088;
const rad = (d) => (d * Math.PI) / 180;

export function makeProjection({ lat0, lon0, lat1, lat2, origin_km: [ox, oy] }) {
  const p0 = rad(lat0), p1 = rad(lat1), p2 = rad(lat2), l0 = rad(lon0);
  const t = (p) => Math.tan(Math.PI / 4 + p / 2);
  const n = Math.abs(p1 - p2) < 1e-12 ? Math.sin(p1) : Math.log(Math.cos(p1) / Math.cos(p2)) / Math.log(t(p2) / t(p1));
  const F = (Math.cos(p1) * t(p1) ** n) / n;
  const rho0 = (R * F) / t(p0) ** n;
  return {
    toWorld(lon, lat) {
      const rho = (R * F) / t(rad(lat)) ** n;
      const th = n * (rad(lon) - l0);
      return [rho * Math.sin(th) - ox, rho * Math.cos(th) - rho0 - oy];
    },
  };
}
