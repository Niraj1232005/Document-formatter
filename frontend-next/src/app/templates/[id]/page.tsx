"use client";

import { useEffect, useState } from "react";
import { supabase } from "@/lib/supabase";
import { useParams } from "next/navigation";

export default function UseTemplatePage() {
  const params = useParams();
  const id = params?.id as string;

  const [template, setTemplate] = useState<any>(null);
  const [formValues, setFormValues] = useState<any>({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;

    const fetchTemplate = async () => {
      const { data, error } = await supabase
        .from("templates")
        .select("*")
        .eq("id", id)
        .single();

      console.log("ID:", id);
      console.log("DATA:", data);
      console.log("ERROR:", error);

      if (error) {
        console.error(error);
        setLoading(false);
        return;
      }

      if (data) {
        setTemplate(data);

        const initialValues: any = {};
        if (Array.isArray(data.placeholders)) {
          data.placeholders.forEach((p: string) => {
            initialValues[p] = "";
          });
        }

        setFormValues(initialValues);
      }

      setLoading(false);
    };

    fetchTemplate();
  }, [id]);

  const handleChange = (key: string, value: string) => {
    setFormValues((prev: any) => ({
      ...prev,
      [key]: value,
    }));
  };

  const generateDocument = async () => {
    if (!template || !template.file_path) {
      alert("Template not ready");
      return;
    }

    try {
      const res = await fetch(
        "http://localhost:5000/generate-from-template",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            file_path: template.file_path,
            fields: formValues || {},
          }),
        }
      );

      if (!res.ok) {
        const error = await res.json();
        alert("Backend error: " + error.error);
        return;
      }

      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);

      const a = document.createElement("a");
      a.href = url;
      a.download = "generated_document.docx";
      a.click();
    } catch (err) {
      console.error(err);
      alert("Something went wrong");
    }
  };

  if (loading) return <p className="p-10">Loading...</p>;

  if (!template)
    return <p className="p-10 text-red-500">Template not found.</p>;

  return (
    <div className="p-10 max-w-xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">{template.name}</h1>

      {Array.isArray(template.placeholders) &&
        template.placeholders.map((field: string) => (
          <div key={field} className="mb-4">
            <label className="block mb-1 font-medium">{field}</label>
            <input
              type="text"
              className="border p-2 w-full rounded"
              value={formValues[field] || ""}
              onChange={(e) => handleChange(field, e.target.value)}
            />
          </div>
        ))}

      <button
        onClick={generateDocument}
        className="bg-blue-600 text-white px-4 py-2 rounded w-full"
      >
        Generate Document
      </button>
    </div>
  );
}