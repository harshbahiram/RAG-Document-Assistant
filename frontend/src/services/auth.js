import { neonAuth } from "../lib/neon";

export const signUp = async (email, password) => {
  const { data, error } = await neonAuth.signUp({
    email,
    password,
    options: {
      data: {
        displayName: email.split("@")[0],
      },
    },
  });

  if (error) throw error;
  return data;
};

export const signIn = async (email, password) => {
  const { data, error } = await neonAuth.signInWithPassword({
    email,
    password,
  });

  if (error) throw error;
  return data;
};

export const signOut = async () => {
  const { error } = await neonAuth.signOut();

  if (error) throw error;
};

export const getSession = async () => {
  const { data, error } = await neonAuth.getSession();

  if (error) throw error;
  return data.session;
};

export const onAuthStateChange = (callback) => {
  const { data } = neonAuth.onAuthStateChange(
    (event, session) => {
      callback(event, session);
    }
  );

  return data.subscription;
};