"use client";

import { useState } from "react";
import { supabase } from "@/lib/supabase";

export default function TemplateBuilder() {
  const [name, setName] = useState("");
  const [content, setContent] = useState("");

  const saveTemplate = async () => {
    const { data: userData } = await supabase.auth.getUser();

    await supabase.from("templates").insert({
      name,
      content: { raw: content },
      created_by: userData.user?.id,
    });

    alert("Template Saved");
  };

  return (
    <div className="p-10">
      <h1 className="text-2xl font-bold mb-4">Create Template</h1>

      <input
        placeholder="Template Name"
        className="border p-2 mb-4 w-full"
        value={name}
        onChange={(e) => setName(e.target.value)}
      />

      <textarea
        placeholder="Template Content (for now simple text)"
        className="border p-2 w-full h-40"
        value={content}
        onChange={(e) => setContent(e.target.value)}
      />

      <button
        onClick={saveTemplate}
        className="bg-green-600 text-white px-4 py-2 mt-4 rounded"
      >
        Save Template
      </button>
    </div>
  );
}