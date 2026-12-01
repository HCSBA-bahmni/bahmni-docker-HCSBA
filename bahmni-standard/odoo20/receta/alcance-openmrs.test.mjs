import { test } from "node:test";
import assert from "node:assert/strict";
import { limitarEncuentros } from "./alcance-openmrs.mjs";

test("sólo reenvía recetas internas y cambios sobre una receta interna", async () => {
  const dosingInstructions = JSON.stringify({ snre: { destino: "interno", grupo: "receta", indice: 0 } });
  const openmrs = "http://openmrs:8080/openmrs";
  const encounter = new URL(openmrs + "/ws/rest/v1/encounter/test");
  encounter.searchParams.set("v", "custom:(uuid,orders:(uuid,action,previousOrder:(uuid,careSetting)))");
  let requested;
  const reader = limitarEncuentros(async (url) => {
    requested = new URL(url);
    return Response.json({ orders: [
      { uuid: "receta", dosingInstructions },
      { uuid: "tratamiento", dosingInstructions: "texto libre" },
      { uuid: "externa", dosingInstructions: dosingInstructions.replace("interno", "snre") },
      { uuid: "suspensión", action: "DISCONTINUE", previousOrder: { dosingInstructions } },
      { uuid: "revisión", action: "REVISE", previousOrder: { dosingInstructions } },
      { uuid: "otro-cambio", action: "REVISE", previousOrder: {} },
    ] });
  }, openmrs);
  const body = await (await reader(encounter)).json();
  assert.deepEqual(body.orders.map(({uuid}) => uuid), ["receta", "suspensión", "revisión"]);
  assert.match(requested.searchParams.get("v"), /previousOrder:\(uuid,dosingInstructions,/);
});
