"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { apiFetch, ApiError } from "@/lib/api";
import type { TaskPriority, WorkspacePreferences } from "@/types/workspace";

export default function SettingsPage() {
  const [prefs, setPrefs] = useState<WorkspacePreferences>({
    theme: "light",
    compact_mode: false,
    default_task_priority: "medium",
    daily_digest_enabled: true,
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<WorkspacePreferences>("/api/preferences")
      .then((data) => {
        setPrefs(data);
        setError(null);
      })
      .catch((err) => {
        setError(
          err instanceof ApiError && err.status === 401
            ? "Please sign in at /auth to manage your preferences."
            : "Could not load preferences from backend."
        );
      })
      .finally(() => setLoading(false));
  }, []);

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setMessage(null);
    setError(null);
    try {
      const updated = await apiFetch<WorkspacePreferences>("/api/preferences", {
        method: "PATCH",
        body: JSON.stringify(prefs),
      });
      setPrefs(updated);
      setMessage("Preferences saved.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save preferences.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="space-y-6 max-w-xl">
      <h1 className="text-2xl font-bold">Workspace Settings</h1>

      {error && (
        <p className="text-sm text-red-600 bg-red-50 p-3 rounded-lg border border-red-200">
          {error}
        </p>
      )}
      {message && (
        <p className="text-sm text-emerald-700 bg-emerald-50 p-3 rounded-lg border border-emerald-200">
          {message}
        </p>
      )}

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Preferences</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSave} className="space-y-4">
            <div className="space-y-1">
              <label className="text-sm font-medium">Theme</label>
              <select
                value={prefs.theme}
                disabled={loading}
                onChange={(e) =>
                  setPrefs((p) => ({
                    ...p,
                    theme: e.target.value as WorkspacePreferences["theme"],
                  }))
                }
                className="w-full h-9 rounded-md border px-3 text-sm bg-white"
              >
                <option value="light">Light</option>
                <option value="dark">Dark</option>
                <option value="system">System</option>
              </select>
            </div>

            <div className="space-y-1">
              <label className="text-sm font-medium">Default Task Priority</label>
              <select
                value={prefs.default_task_priority}
                disabled={loading}
                onChange={(e) =>
                  setPrefs((p) => ({
                    ...p,
                    default_task_priority: e.target.value as TaskPriority,
                  }))
                }
                className="w-full h-9 rounded-md border px-3 text-sm bg-white"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </div>

            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={prefs.compact_mode}
                disabled={loading}
                onChange={(e) =>
                  setPrefs((p) => ({ ...p, compact_mode: e.target.checked }))
                }
                className="h-4 w-4"
              />
              Compact Mode
            </label>

            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={prefs.daily_digest_enabled}
                disabled={loading}
                onChange={(e) =>
                  setPrefs((p) => ({ ...p, daily_digest_enabled: e.target.checked }))
                }
                className="h-4 w-4"
              />
              Enable Daily Digest
            </label>

            <Button type="submit" disabled={loading || saving}>
              {saving ? "Saving..." : "Save Preferences"}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}

