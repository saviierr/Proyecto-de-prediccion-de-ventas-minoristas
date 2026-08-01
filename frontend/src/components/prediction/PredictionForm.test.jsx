import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import PredictionForm from "./PredictionForm.jsx";
import { ApiError } from "../../api/client.js";
import * as predictApi from "../../api/predictApi.js";

vi.mock("../../api/predictApi.js");

const META = {
  trained_stores: [{ store_nbr: 44, city: "Quito", state: "Pichincha" }],
  trained_families: ["GROCERY I"],
  date_min: "2013-01-01",
  date_max: "2017-12-26",
};

async function fillValidForm() {
  await waitFor(() => screen.getByLabelText("Tienda"));
  fireEvent.change(screen.getByLabelText("Fecha"), { target: { value: "2017-08-16" } });
  fireEvent.change(screen.getByLabelText("Tienda"), { target: { value: "44" } });
  fireEvent.change(screen.getByLabelText("Familia"), { target: { value: "GROCERY I" } });
  fireEvent.change(screen.getByLabelText("En promoción"), { target: { value: "12" } });
}

describe("PredictionForm — integración frontend/backend (WP-42)", () => {
  beforeEach(() => {
    predictApi.getMeta.mockResolvedValue(META);
  });

  it("carga tiendas y familias desde /meta al montar", async () => {
    render(<PredictionForm onSuccess={vi.fn()} />);
    expect(await screen.findByText("Quito · Tienda 44")).toBeInTheDocument();
    expect(screen.getByText("GROCERY I")).toBeInTheDocument();
  });

  it("muestra 'Calculando…' y deshabilita el botón mientras espera la respuesta", async () => {
    let resolvePredict;
    predictApi.predictOne.mockReturnValue(
      new Promise((resolve) => {
        resolvePredict = resolve;
      }),
    );

    render(<PredictionForm onSuccess={vi.fn()} />);
    await fillValidForm();
    fireEvent.click(screen.getByRole("button", { name: /predecir/i }));

    const button = await screen.findByRole("button", { name: /calculando/i });
    expect(button).toBeDisabled();

    resolvePredict({ prediction: 1, unit: "unidades", model_version: "1.0.0", features_used: {} });
    await waitFor(() => expect(screen.getByRole("button", { name: /predecir/i })).not.toBeDisabled());
  });

  it("una predicción exitosa invoca onSuccess con el resultado y el payload enviado", async () => {
    const onSuccess = vi.fn();
    const result = { prediction: 6671.22, unit: "unidades", model_version: "1.0.0", features_used: {} };
    predictApi.predictOne.mockResolvedValue(result);

    render(<PredictionForm onSuccess={onSuccess} />);
    await fillValidForm();
    fireEvent.click(screen.getByRole("button", { name: /predecir/i }));

    await waitFor(() => expect(onSuccess).toHaveBeenCalledWith(result, {
      date: "2017-08-16",
      store_nbr: 44,
      family: "GROCERY I",
      onpromotion: 12,
    }));
  });

  it("un error de validación (HU-04) se muestra en un Alert, en español", async () => {
    predictApi.predictOne.mockRejectedValue(
      new ApiError(422, "Fecha 2030-01-01 fuera de rango. Valores válidos: 2013-01-01 a 2017-12-26", "validation"),
    );

    render(<PredictionForm onSuccess={vi.fn()} />);
    await fillValidForm();
    fireEvent.click(screen.getByRole("button", { name: /predecir/i }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Fecha 2030-01-01 fuera de rango. Valores válidos: 2013-01-01 a 2017-12-26",
    );
  });

  it("un error de conexión (backend caído) muestra un mensaje distinto al de validación", async () => {
    predictApi.predictOne.mockRejectedValue(
      new ApiError(0, "No se pudo conectar con el backend.", "connection"),
    );

    render(<PredictionForm onSuccess={vi.fn()} />);
    await fillValidForm();
    fireEvent.click(screen.getByRole("button", { name: /predecir/i }));

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("No se pudo conectar con el backend.");
    expect(alert).not.toHaveTextContent("fuera de rango");
  });
});
