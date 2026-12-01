"use client";

import { useEffect, useSyncExternalStore } from "react";

/**
 * Light and dark for the console and the login page. The landing page and the docs
 * are always dark, so the choice is applied to <html> only while a `ThemeScope` is
 * mounted, and taken off again when the visitor leaves for the landing page.
 *
 * `THEME_SCRIPT` runs before first paint (see app/layout.tsx) so the console never
 * flashes the wrong theme on load. Light is the default; dark is one click away.
 */
export type Theme = "light" | "dark";

const KEY = "opscend-theme";
const listeners = new Set<() => void>();

/** What a visitor gets before they have chosen. */
const DEFAULT: Theme = "light";

export const THEME_SCRIPT = `(function(){var t="${DEFAULT}";try{t=localStorage.getItem("${KEY}")||t}catch(e){}if(t==="light"&&/^\\/(console|login)(\\/|$)/.test(location.pathname))document.documentElement.dataset.theme="light"})()`;

function stored(): Theme {
  try {
    const saved = window.localStorage.getItem(KEY);
    return saved === "light" || saved === "dark" ? saved : DEFAULT;
  } catch {
    return DEFAULT; // private windows can refuse storage
  }
}

function apply(theme: Theme | null) {
  const root = document.documentElement;
  if (theme === "light") root.dataset.theme = "light";
  else delete root.dataset.theme;
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  window.addEventListener("storage", listener); // another tab changed it
  return () => {
    listeners.delete(listener);
    window.removeEventListener("storage", listener);
  };
}

export function useTheme(): [Theme, () => void] {
  const theme = useSyncExternalStore<Theme>(subscribe, stored, () => DEFAULT);
  const toggle = () => {
    const next: Theme = theme === "light" ? "dark" : "light";
    try {
      window.localStorage.setItem(KEY, next);
    } catch {
      // not remembered, but still applied for this visit
    }
    apply(next);
    listeners.forEach((listener) => listener());
  };
  return [theme, toggle];
}

/** Mount inside any page that should follow the chosen theme. */
export function ThemeScope() {
  const [theme] = useTheme();
  useEffect(() => {
    apply(theme);
    return () => apply(null);
  }, [theme]);
  return null;
}
