import { CircleMarker, MapContainer, Popup, TileLayer } from "react-leaflet";
import type { MapPoint } from "../types";

const severityColor: Record<string, string> = {
  Aucune: "#86efac",
  Faible: "#a3e635",
  Modérée: "#f59e0b",
  Élevée: "#ef4444",
  Critique: "#b91c1c",
};

export default function DiseaseMap({ points }: { points: MapPoint[] }) {
  return (
    <MapContainer
      center={[30, 5]}
      zoom={2}
      scrollWheelZoom
      style={{ height: "480px", width: "100%", borderRadius: "1rem" }}
    >
      <TileLayer
        attribution='&copy; OpenStreetMap'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {points.map((p, idx) => (
        <CircleMarker
          key={idx}
          center={[p.latitude, p.longitude]}
          radius={Math.min(8 + p.frequency / 4, 28)}
          pathOptions={{
            color: severityColor[p.severity] ?? "#16a34a",
            fillColor: severityColor[p.severity] ?? "#16a34a",
            fillOpacity: 0.5,
          }}
        >
          <Popup>
            <strong>{p.disease_name}</strong>
            <br />
            Région : {p.region}
            <br />
            Fréquence : {p.frequency}
            <br />
            Gravité : {p.severity}
          </Popup>
        </CircleMarker>
      ))}
    </MapContainer>
  );
}
