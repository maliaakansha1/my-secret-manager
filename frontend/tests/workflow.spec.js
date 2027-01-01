import { test, expect } from "@playwright/test";
import { offline } from "./offline";

test.use({ channel: process.env.BROWSER_CHANNEL || "chrome" });
test("user vault and administrator access management", async ({ page }) => {
  const adminPassword = crypto.randomUUID();
  await offline(page, adminPassword);
  const click = (name) =>
    page.getByRole("button", { name, exact: true }).click();
  const fill = (name, value) =>
    page.locator('[name="' + name + '"]').fill(value);
  const username = "tester" + Date.now();
  const password = "Test-" + crypto.randomUUID();
  const signIn = async (user, pw) => {
    await fill("username", user);
    await fill("password", pw);
    await click("Sign in");
  };
  page.on("dialog", (d) => d.accept());
  page.on("pageerror", (e) => console.error(e.message));
  await page.goto("https://localhost/");
  await click("Create account");
  await fill("username", username);
  await fill("email", username + "@example.com");
  await fill("password", password);
  await click("Create account");
  await expect(page.getByText(/Account created/)).toBeVisible();
  await signIn(username, password);
  await click("New secret");
  await expect(page.getByText("Applications")).toHaveCount(0);
  await fill("name", "DB_PASSWORD");
  await fill("value", "First-test");
  await click("Save secret");
  const row = page.locator("tbody tr").first();
  await expect(row).toContainText("DB_PASSWORD");
  const id = (await row.innerText()).match(/#(\d+)/)[1];
  await row.click();
  await expect(page.locator(".inspector")).toBeVisible();
  await page.setViewportSize({ width: 375, height: 810 });
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.setViewportSize({ width: 1280, height: 800 });
  await click("Update secret");
  await fill("name", "DB_PASSWORD_RENAMED");
  await click("Update secret");
  await expect(row).toContainText("DB_PASSWORD_RENAMED");
  await expect(row).toContainText("v1");
  await row.click();
  await click("Reveal");
  await expect(page.getByLabel("Secret value")).toHaveValue("First-test");
  await click("Update secret");
  await fill("value", "Second-test");
  await click("Update secret");
  await expect(row).toContainText("v2");
  await row.click();
  await page.locator(".version").filter({ hasText: "v1" }).click();
  await click("Reveal");
  await expect(page.getByLabel("Secret value")).toHaveValue("First-test");
  await click("Close");
  await click("Sign out");
  await signIn("staff_ui", adminPassword);
  await expect(
    page.getByText(/No successful application retrievals/),
  ).toBeVisible();
  await click("Register application");
  await fill("name", username);
  await fill("description", "test integration");
  await page.locator("dialog form button").click();
  await expect(page.getByText("Application credentials")).toBeVisible();
  const clientId = await page.locator("dialog input").first().inputValue();
  await click("Reveal");
  await expect(page.getByLabel("Secret value")).not.toHaveValue(/•/);
  const clientSecret = await page.getByLabel("Secret value").inputValue();
  const retrieve = () =>
    page.evaluate(
      async ({ id, clientId, clientSecret }) => {
        const response = await fetch(
          "/api/v1/applications/secrets/" + id + "/retrieve/",
          {
            headers: {
              "X-Client-ID": clientId,
              "X-Client-Secret": clientSecret,
            },
          },
        );
        return response.ok
          ? (await response.json()).data.value
          : response.status;
      },
      { id, clientId, clientSecret },
    );
  await click("I saved the credentials");
  await click("Permissions");
  await click("Grant access");
  const selector = page.locator('select[name="secret"]');
  await expect(selector).toHaveValue("");
  await selector.selectOption({
    label: `#${id} — DB_PASSWORD_RENAMED — Owner: ${username}`,
  });
  await expect(selector).toHaveValue(id);
  await page.locator("dialog form button").click();
  await expect(row).toContainText("DB_PASSWORD");
  expect(await retrieve()).toBe("Second-test");
  await row.getByRole("button", { name: "Revoke" }).click();
  await expect(page.getByText("No permissions to show.")).toBeVisible();
  expect(await retrieve()).toBe(403);
  await click("Dashboard");
  await expect(page.locator(".bars > div").last()).toHaveText(/^1/);
  await click("Applications");
  await row.getByText("Rotate").click();
  await click("I saved the credentials");
  await row.getByText("Deactivate").click();
  await expect(row).toContainText("Inactive");
  await click("Audit logs");
  await expect(page.locator("table")).toContainText(
    "Application status updated",
  );
  await page.setViewportSize({ width: 375, height: 810 });
  await click("Menu");
  await click("Sign out");
  await expect(page.getByText("Welcome back")).toBeVisible();
});
