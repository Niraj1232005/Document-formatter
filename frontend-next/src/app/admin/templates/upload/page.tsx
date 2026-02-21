"use client";

import { useState } from "react";
import { supabase } from "@/lib/supabase";

export default function UploadTemplate() {
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(false);

  const uploadTemplate = async () => {
    if (!file || !name) {
      alert("Please provide template name and file");
      return;
    }

    try {
      setLoading(true);

      // Get logged in user
      const { data: userData } = await supabase.auth.getUser();

      if (!userData.user) {
        alert("Not authenticated");
        return;
      }

      // Send file to Flask for placeholder extraction
      const formData = new FormData();
      formData.append("file", file);

      const backendRes = await fetch(
        "http://localhost:5000/upload-template",
        {
          method: "POST",
          body: formData,
        }
      );
      

      if (!backendRes.ok) {
        throw new Error("Flask upload failed");
      }

      const backendData = await backendRes.json();

      const placeholders = backendData.placeholders || [];

      // Upload file to Supabase Storage
      const fileName = `${Date.now()}_${file.name}`;

      const { error: uploadError } = await supabase.storage
        .from("templates")
        .upload(fileName, file);

      if (uploadError) {
        throw uploadError;
      }

      // Save template record in database
      const { error: dbError } = await supabase.from("templates").insert({
        name,
        file_path: fileName,
        placeholders,
        created_by: userData.user.id,
      });

      if (dbError) {
        throw dbError;
      }

      alert("Template uploaded successfully 🚀");

      // Reset form
      setFile(null);
      setName("");
    } catch (error: any) {
      console.error(error);
    //   alert("Something went wrong");
      alert(JSON.stringify(error));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-10 max-w-xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">Upload Word Template</h1>

      <input
        type="text"
        placeholder="Template Name"
        className="border p-2 mb-4 w-full rounded"
        value={name}
        onChange={(e) => setName(e.target.value)}
      />

      <input
        type="file"
        accept=".docx"
        className="mb-4"
        onChange={(e) => setFile(e.target.files?.[0] || null)}
      />

      <button
        onClick={uploadTemplate}
        disabled={loading}
        className="bg-green-600 text-white px-4 py-2 rounded w-full"
      >
        {loading ? "Uploading..." : "Upload Template"}
      </button>
    </div>
  );
}