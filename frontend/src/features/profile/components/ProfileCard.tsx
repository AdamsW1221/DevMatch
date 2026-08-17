import { Users, BookOpen } from "lucide-react";

const GithubIcon = () => (
  <svg width="11" height="11" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
    <path d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.531 1.032 1.531 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.02 10.02 0 0 0 22 12.017C22 6.484 17.522 2 12 2Z"/>
  </svg>
);
import type { GithubUser } from "../types";

type Props = { user: GithubUser };

export function ProfileCard({ user }: Props) {
  return (
    <div className="glass rounded-2xl p-6 border border-white/5 flex flex-col sm:flex-row gap-5 items-start sm:items-center">
      {/* Avatar */}
      <div className="relative flex-shrink-0">
        <img
          src={user.avatar_url}
          alt={user.login}
          className="w-20 h-20 rounded-2xl border-2 border-neon/30 object-cover"
        />
        <div className="absolute -bottom-1 -right-1 w-5 h-5 rounded-full bg-neon flex items-center justify-center">
          <GithubIcon />
        </div>
      </div>

      {/* Info */}
      <div className="flex-1 min-w-0">
        <h2 className="text-xl font-bold text-white truncate">{user.name ?? user.login}</h2>
        <p className="font-mono text-neon text-sm">@{user.login}</p>
        {user.bio && <p className="text-slate-400 text-sm mt-1 line-clamp-2">{user.bio}</p>}

        <div className="flex gap-5 mt-3">
          <Stat Icon={BookOpen} value={user.public_repos} label="repos" />
          <Stat Icon={Users} value={user.followers} label="followers" />
        </div>
      </div>
    </div>
  );
}

function Stat({ Icon, value, label }: { Icon: typeof Users; value: number; label: string }) {
  return (
    <div className="flex items-center gap-1.5 text-slate-400 text-sm">
      <Icon size={13} />
      <span className="font-mono text-white font-medium">{value}</span>
      <span>{label}</span>
    </div>
  );
}
