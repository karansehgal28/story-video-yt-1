import { Config } from "@remotion/cli/config";
Config.setChromiumOpenGlRenderer("angle");
import { existsSync } from "fs";
// cloud containers can't download Remotion's browser: use the pre-installed headless shell when it is there
const PW = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const BROWSER = process.env.REMOTION_BROWSER || (existsSync(PW) ? PW : null);
if (BROWSER) Config.setBrowserExecutable(BROWSER);
