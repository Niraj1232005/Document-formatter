"use client";

import { useEffect, useState } from "react";
import { supabase } from "@/lib/supabase";
import Link from "next/link";

export default function TemplatesPage() {
  const [templates, setTemplates] = useState<any[]>([]);

  useEffect(() => {
    const fetchTemplates = async () => {
      const { data } = await supabase
  .from("templates")
  .select("*")
  .not("file_path", "is", null);
    
      if (data) setTemplates(data);
    };

    fetchTemplates();
  }, []);

  return (
    <div className="p-10">
      <h1 className="text-2xl font-bold mb-6">Templates</h1>

      {templates.map((template) => (
        <div
          key={template.id}
          className="border p-4 mb-4 rounded"
        >
          <h2 className="font-semibold">{template.name}</h2>

          <Link
            href={`/templates/${template.id}`}
            className="text-blue-500"
          >
            Use Template →
          </Link>
        </div>
      ))}
    </div>
  );
}