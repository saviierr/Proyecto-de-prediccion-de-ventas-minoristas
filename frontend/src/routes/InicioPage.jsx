import { Link } from "react-router-dom";
import Button from "../components/ui/Button.jsx";
import { IconStore, IconLogistics, IconPurchasing } from "../components/icons/icons.jsx";

/**
 * Réplica del hero del prototipo, con una corrección de honestidad: el
 * prototipo mostraba "$341.350 · demanda estimada próx. 7 días · ▲8.2%" como
 * cifra de ejemplo — un número que no sale de ningún endpoint real (no existe
 * un endpoint de demanda agregada a 7 días). En su lugar, la tarjeta muestra
 * las métricas REALES y ya publicadas del modelo (RMSE/MAE/R², idénticas a
 * las de app/api.py y models/model_card.md) — no se inventa ningún dato.
 */
export default function InicioPage() {
  return (
    <section className="view">
      <div className="hero">
        <div>
          <div className="eyebrow">Predicción de ventas minoristas</div>
          <h2 className="thesis">
            Deja de pedir <em>a ojo</em>.
            <br />
            Pide con evidencia.
          </h2>
          <p>
            Estima cuánto venderá mañana cada familia de producto en cada tienda, a partir del
            historial real de ventas, el calendario de feriados y el precio del petróleo. Un
            número defendible para decidir cuánto reabastecer.
          </p>
        </div>
        <div className="hero-visual">
          <div className="hv-label">Desempeño del modelo · validación real</div>
          <div className="hv-num">R² 0.9568</div>
          <div className="hv-label hv-accent">LightGBM entrenado sobre 2013-2017</div>
          <div className="hv-metrics">
            <div className="hv-metric">
              <span className="hv-label">RMSE</span>
              <b>293.36</b>
            </div>
            <div className="hv-metric">
              <span className="hv-label">MAE</span>
              <b>88.06</b>
            </div>
          </div>
        </div>
      </div>

      <div className="roles">
        <div className="card role">
          <div className="r-ic">
            <IconStore width={18} height={18} />
          </div>
          <h5>Gerente de sucursal</h5>
          <p>Ajusta el pedido diario de cada percha sin sobrestock ni quiebres.</p>
        </div>
        <div className="card role">
          <div className="r-ic">
            <IconLogistics width={18} height={18} />
          </div>
          <h5>Analista de logística</h5>
          <p>Compara varias tiendas para priorizar despachos desde el centro de acopio.</p>
        </div>
        <div className="card role">
          <div className="r-ic">
            <IconPurchasing width={18} height={18} />
          </div>
          <h5>Jefe de compras</h5>
          <p>Negocia volúmenes agregados con proveedores sobre demanda proyectada.</p>
        </div>
      </div>

      <div className="divider" />
      <div className="actions">
        <Link to="/prediccion">
          <Button variant="primary">Nueva predicción</Button>
        </Link>
        <Link to="/contexto">
          <Button variant="secondary">Ver contexto histórico</Button>
        </Link>
      </div>
    </section>
  );
}
