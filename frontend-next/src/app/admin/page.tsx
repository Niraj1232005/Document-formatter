"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { getUserRole } from "@/lib/getUserRole";

export default function AdminPage() {
  const router = useRouter();

  useEffect(() => {
    const checkAdmin = async () => {
      const role = await getUserRole();

      if (role !== "admin") {
        router.push("/dashboard");
      }
    };

    checkAdmin();
    <button
  onClick={() => router.push("/admin/templates")}
  className="bg-blue-600 text-white px-4 py-2 rounded mt-4"
>
  Manage Templates
</button>
}, []);

  return (
    <div className="min-h-screen flex items-center justify-center">
      <h1 className="text-2xl font-bold">Admin Panel</h1>
    </div>
    
  );
}
<button
  onClick={() => router.push("/admin/templates")}
  className="bg-blue-600 text-white px-4 py-2 rounded mt-4"
>
  Manage Templates
</button>