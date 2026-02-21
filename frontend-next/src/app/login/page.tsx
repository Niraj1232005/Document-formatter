"use client";

import { supabase } from "@/lib/supabase";
import { useEffect } from "react";
import { useRouter } from "next/navigation";


export default function LoginPage() {

  const loginWithGoogle = async () => {
    await supabase.auth.signInWithOAuth({
  provider: "google",
  options: {
    redirectTo: "http://localhost:3000/dashboard",
  },
});

  };

  const loginWithGithub = async () => {
    await supabase.auth.signInWithOAuth({
  provider: "github",
  options: {
    redirectTo: "http://localhost:3000/dashboard",
  },
});

  };

  const router = useRouter();

useEffect(() => {
  const checkSession = async () => {
    const { data } = await supabase.auth.getUser();
    if (data.user) {
      router.push("/dashboard");
    }
  };

  checkSession();
}, []);


  return (
    <div className="flex flex-col items-center justify-center min-h-screen gap-4">
      <h1 className="text-2xl font-bold">Login</h1>

      <button
        onClick={loginWithGoogle}
        className="bg-blue-500 text-white px-4 py-2 rounded"
      >
        Login with Google
      </button>

      <button
        onClick={loginWithGithub}
        className="bg-gray-800 text-white px-4 py-2 rounded"
      >
        Login with GitHub
      </button>
    </div>
  );
}