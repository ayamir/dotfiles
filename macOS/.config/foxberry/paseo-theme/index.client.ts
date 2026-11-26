import type { PluginClientContext } from "@getpaseo/plugin/client";

export default function contribute(client: PluginClientContext) {
  const removeFoxberry = client.addTheme({
    "id": "foxberry",
    "name": "Foxberry",
    "appearance": "light",
    "colors": {
      "background": "#ECEFF4",
      "foreground": "#3B4252",
      "raised": "#E5E9F0",
      "control": "#D8DEE9",
      "border": "#C9D0DC",
      "accent": "#A35E75",
      "mutedForeground": "#6A7488",
      "ring": "#5374B3",
      "sidebar": "#E5E9F0"
    }
  });
  const removeNord = client.addTheme({
    "id": "nord",
    "name": "Nord",
    "appearance": "dark",
    "colors": {
      "background": "#2E3440",
      "foreground": "#D8DEE9",
      "raised": "#3B4252",
      "control": "#434C5E",
      "border": "#4C566A",
      "accent": "#88C0D0",
      "mutedForeground": "#A6B2C8",
      "ring": "#81A1C1",
      "sidebar": "#2E3440"
    }
  });
  return () => {
    removeNord();
    removeFoxberry();
  };
}
