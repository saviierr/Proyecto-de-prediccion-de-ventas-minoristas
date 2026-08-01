import { afterEach } from "vitest";
import { cleanup } from "@testing-library/react";
import "@testing-library/jest-dom/vitest";

// Sin esto, cada render() de un test se acumula en el mismo document.body y
// las queries de getByLabelText encuentran duplicados entre tests.
afterEach(() => cleanup());
