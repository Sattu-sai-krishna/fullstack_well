import { useState } from "react";

const DEFAULTS = {
  user_name: "",
  hours_worked: 8,
  sleep_hours: 7,
  stress_level: 5,
  exercise_freq: 2,
  tasks_completed: 10,
};

const FIELDS = [
  { key: "hours_worked", label: "Hours worked / day", min: 0, max: 24, step: 0.5 },
  { key: "sleep_hours", label: "Sleep / day (hrs)", min: 0, max: 24, step: 0.5 },
  { key: "stress_level", label: "Stress level (1-10)", min: 1, max: 10, step: 1 },
  { key: "exercise_freq", label: "Exercise sessions / week", min: 0, max: 14, step: 1 },
  { key: "tasks_completed", label: "Tasks completed / day", min: 0, max: 100, step: 1 },
];

export default function InputForm({ onSubmit, loading }) {
  const [form, setForm] = useState(DEFAULTS);

  const handleChange = (key, value) => {
    setForm((prev) => ({ ...prev, [key]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const payload = {
      user_name: form.user_name || "ENTER THE NAME",
      hours_worked: Number(form.hours_worked),
      sleep_hours: Number(form.sleep_hours),
      stress_level: Number(form.stress_level),
      exercise_freq: Number(form.exercise_freq),
      tasks_completed: Number(form.tasks_completed),
    };
    onSubmit(payload);
  };

  return (
    <form className="card" onSubmit={handleSubmit}>
      <h2>Submit your data</h2>

      <label className="field">
        Name (optional)
        <input
          type="text"
          placeholder="ENTER THE NAME"
          value={form.user_name}
          onChange={(e) => handleChange("user_name", e.target.value)}
        />
      </label>

      {FIELDS.map((f) => (
        <label className="field" key={f.key}>
          {f.label}: <span className="value">{form[f.key]}</span>
          <input
            type="range"
            min={f.min}
            max={f.max}
            step={f.step}
            value={form[f.key]}
            onChange={(e) => handleChange(f.key, e.target.value)}
          />
        </label>
      ))}

      <button type="submit" disabled={loading}>
        {loading ? "Analyzing…" : "Analyze"}
      </button>
    </form>
  );
}
