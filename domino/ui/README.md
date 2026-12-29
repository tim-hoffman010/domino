# Domino UI

Run the commands below from the repository root. If Node was installed locally under `.venv/node`, first run `export PATH="$PWD/.venv/node/bin:$PATH"`.

```sh
npm --prefix domino/ui ci
npm --prefix domino/ui run build
.venv/bin/python -m domino.ui
```

Visit [the local app](http://127.0.0.1:8765). The previous `python serve.py` command also works.

- Run `npm --prefix domino/ui run dev` in another terminal to rebuild after edits. Refresh the browser to load the latest build.
- Run `npm --prefix domino/ui test` for the production build and mocked interaction tests.
- Build the React app before running `uv build` so the wheel includes the static assets.

The server binds to loopback only. It reads credentials from the repository environment. Opening the form loads active Polymarket topics and makes one paid model request for three examples, cached for the day in the running server. The form has built-in examples if the request fails. Submitting an analysis makes additional paid requests. The synchronous pipeline may take several minutes. History lives in React state and clears on page refresh.

## Deploy to Vercel

Run `vercel --prod` from the repository root with the Vercel CLI linked to the Domino project. Vercel builds the React frontend and serves the two Python functions in `api/`. A CLI deployment uses the current working tree. Pushing to GitHub does not publish updates unless the repository is connected to Vercel.

Keep Vercel Authentication enabled for **All Deployments** to restrict access to the paid endpoints. Set `OPENAI_API_KEY` as a sensitive Production environment variable and redeploy after changing it. Local environment files are excluded from uploads.

The hosted analysis function has a 300-second timeout. Example generation is cached per warm Python instance, so a cold start can generate another set of examples.
