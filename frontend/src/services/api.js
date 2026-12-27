function describe(error) {
  if (typeof error === "string") return error;
  return Object.entries(error)
    .map(
      ([key, value]) =>
        (/^\d+$|^non_field_errors$/.test(key) ? "" : key + " — ") +
        describe(value),
    )
    .join(" ");
}

export function client(token, onExpired) {
  return async (path, method = "GET", data) => {
    const headers = { Accept: "application/json" };
    if (token) headers.Authorization = "Token " + token;
    if (data) headers["Content-Type"] = "application/json";
    const response = await fetch("/api/v1/" + path, {
      method,
      headers,
      body: JSON.stringify(data),
      cache: "no-store",
      redirect: "error",
      credentials: "omit",
      signal: AbortSignal.timeout(20000),
    }).catch(() => {
      throw Error("Unable to reach Django. Check the server and try again.");
    });
    const result = await response.json().catch(() => null);
    if (response.status === 401 && token) onExpired();
    if (!response.ok || !result || !result.success) {
      const message =
        !result || response.status >= 500
          ? "Server unavailable. Check Django and the database."
          : describe(
              result.errors || result.detail || result.message || result,
            );
      throw Object.assign(Error(message), { status: response.status });
    }
    return result;
  };
}

export async function identify(api) {
  try {
    // AuditLogListView checks staff access without recording a spurious denial.
    await api("audit/?action=ROLE_CHECK");
    return true;
  } catch (error) {
    if (error.status === 403) return false;
    throw error;
  }
}
