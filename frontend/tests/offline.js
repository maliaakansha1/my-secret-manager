import { spawn } from "node:child_process";
import { createInterface } from "node:readline";
import { join, resolve } from "node:path";

// Exercise the built React app against Django in memory without a listening socket.
export async function offline(page, password) {
  const python =
    process.env.TEST_PYTHON || resolve("../venv/Scripts/python.exe");
  const child = spawn(
    python,
    [
      "-u",
      "-c",
      `
import os,sys,json,django
os.environ['DJANGO_SETTINGS_MODULE']='config.settings'
from django.conf import settings
settings.DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':':memory:'}}
settings.SECURE_SSL_REDIRECT=False
settings.ALLOWED_HOSTS=['localhost']
django.setup()
from django.core.management import call_command
call_command('migrate',verbosity=0)
from django.contrib.auth import get_user_model
from django.test import Client
get_user_model().objects.create_user('staff_ui',password=sys.stdin.readline().strip(),is_staff=True)
for line in sys.stdin:
    r=json.loads(line)
    res=Client().generic(r['method'],r['path'],r['body'] or '',content_type='application/json',HTTP_HOST='localhost',HTTP_AUTHORIZATION=r['auth'],HTTP_ACCEPT='application/json',HTTP_X_CLIENT_ID=r['client'],HTTP_X_CLIENT_SECRET=r['secret'])
    print(json.dumps(dict(status=res.status_code,body=res.content.decode())))
`,
    ],
    { cwd: resolve(".."), stdio: ["pipe", "pipe", "inherit"] },
  );
  child.stdin.write(password + "\n");
  const lines = createInterface({ input: child.stdout })[
    Symbol.asyncIterator
  ]();
  let queue = Promise.resolve();
  await page.route("https://localhost/**", async (route) => {
    const r = route.request();
    const url = new URL(r.url());
    const path = url.pathname;
    if (!path.startsWith("/api/v1/")) {
      if (path !== "/" && !path.startsWith("/assets/")) return route.abort();
      return route.fulfill({
        path: join("dist", path === "/" ? "index.html" : path),
      });
    }
    queue = queue.then(async () => {
      child.stdin.write(
        JSON.stringify({
          path: path + url.search,
          method: r.method(),
          auth: r.headers().authorization || "",
          client: r.headers()["x-client-id"] || "",
          secret: r.headers()["x-client-secret"] || "",
          body: r.postData(),
        }) + "\n",
      );
      const line = await lines.next();
      if (line.done) throw Error("Django test client stopped");
      return route.fulfill({
        ...JSON.parse(line.value),
        contentType: "application/json",
      });
    });
    return queue;
  });
  page.on("close", () => child.stdin.end());
}
