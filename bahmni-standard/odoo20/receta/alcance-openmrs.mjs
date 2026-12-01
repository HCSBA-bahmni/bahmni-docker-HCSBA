function recetaInterna(order) {
  if (!order?.dosingInstructions) return false;
  try {
    const { snre } = JSON.parse(order.dosingInstructions);
    return snre?.destino === "interno" && Boolean(snre.grupo) && Number.isInteger(snre.indice);
  } catch {
    return false;
  }
}

export function limitarEncuentros(fetchOriginal, openmrsUrl) {
  const openmrs = new URL(openmrsUrl);
  const base = openmrs.pathname.replace(/\/$/, "");
  const rutaEncuentro = `${base}/ws/rest/v1/encounter/`;
  return async (input, options) => {
    const url = new URL(input);
    const representation = url.searchParams.get("v");
    if (url.origin !== openmrs.origin || !url.pathname.startsWith(rutaEncuentro) ||
        !representation?.includes("orders:(uuid,action,") || !representation.includes("previousOrder:(uuid,")) {
      return fetchOriginal(input, options);
    }

    url.searchParams.set("v", representation
      .replace("orders:(uuid,action,", "orders:(uuid,action,dosingInstructions,")
      .replace("previousOrder:(uuid,", "previousOrder:(uuid,dosingInstructions,"));
    const response = await fetchOriginal(url, options);
    if (!response.ok) return response;
    const encuentro = await response.json();
    if (!Array.isArray(encuentro.orders)) throw new Error("OpenMRS no devolvió las órdenes del encuentro");
    return Response.json({
      ...encuentro,
      orders: encuentro.orders.filter((order) => recetaInterna(order) ||
        (["REVISE", "DISCONTINUE"].includes(order.action) && recetaInterna(order.previousOrder))),
    });
  };
}

if (process.env.OPENMRS_URL) {
  globalThis.fetch = limitarEncuentros(globalThis.fetch, process.env.OPENMRS_URL);
}
