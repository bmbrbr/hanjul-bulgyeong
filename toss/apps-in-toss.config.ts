import { defineConfig } from "@apps-in-toss/web-framework/config";

export default defineConfig({
  appName: "hanjul-bulgyeong",
  permissions: [],
  navigationBar: { withBackButton: true, withHomeButton: false, theme: "light" },
  webView: { bounces: false, pullToRefreshEnabled: false, overScrollMode: "never", mediaPlaybackRequiresUserAction: false, allowsInlineMediaPlayback: true },
  webBundleDir: "dist",
});
