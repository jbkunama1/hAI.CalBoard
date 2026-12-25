import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'hai.calboard',
  appName: 'hAI.CalBoard',
  webDir: 'www',
  server: { url: 'https://calboard.arbeitermili.eu', cleartext: false }
};

export default config;
