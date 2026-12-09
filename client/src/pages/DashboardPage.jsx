import { useAuth } from "../hooks/useAuth";

export default function DashboardPage() {
  const { user } = useAuth();

  return (
    <section className="dashboard">
      <h1>Welcome, {user.username}</h1>

      <p>Manage your assets, track maintenance, and keep everything running smoothly.</p>
    </section>
  );
}
