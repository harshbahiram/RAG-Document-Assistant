import { createAuthClient } from "@neon/auth";
import { SupabaseAuthAdapter } from "@neon/auth/vanilla/adapters";

const neonAuthUrl = import.meta.env.VITE_NEON_AUTH_URL;

if (!neonAuthUrl) {
  throw new Error("Neon Auth URL is missing.");
}

export const neonAuth = createAuthClient(neonAuthUrl, {
  adapter: SupabaseAuthAdapter(),
});