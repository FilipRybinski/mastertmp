"use client";
import { useState } from "react";

export default function ContactPage() {
  const [model, setModel] = useState({ name: "", email: "", subject: "", message: "" });
  const [submitted, setSubmitted] = useState(false);
  const [success, setSuccess] = useState(false);

  const isValidEmail = (e: string) => /\S+@\S+\.\S+/.test(e);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitted(true);
    const ok = !!(model.name && isValidEmail(model.email) && model.subject && model.message);
    setSuccess(ok);
  };

  return (
    <div className="container py-4">
      <h2>Contact us</h2>
      <form className="row g-3" onSubmit={submit} noValidate>
        <div className="col-md-6">
          <label className="form-label">Name</label>
          <input className="form-control" value={model.name} onChange={e => setModel({ ...model, name: e.target.value })} />
          {submitted && !model.name && <div className="text-danger">Name is required.</div>}
        </div>
        <div className="col-md-6">
          <label className="form-label">Email</label>
          <input className="form-control" value={model.email} onChange={e => setModel({ ...model, email: e.target.value })} />
          {submitted && (!model.email || !isValidEmail(model.email)) && <div className="text-danger">Valid email is required.</div>}
        </div>
        <div className="col-12">
          <label className="form-label">Subject</label>
          <input className="form-control" value={model.subject} onChange={e => setModel({ ...model, subject: e.target.value })} />
          {submitted && !model.subject && <div className="text-danger">Subject is required.</div>}
        </div>
        <div className="col-12">
          <label className="form-label">Message</label>
          <textarea className="form-control" rows={4} value={model.message} onChange={e => setModel({ ...model, message: e.target.value })}></textarea>
          {submitted && !model.message && <div className="text-danger">Message is required.</div>}
        </div>
        <div className="col-12">
          <button className="btn btn-primary" type="submit">Send</button>
        </div>
        {success && <div className="alert alert-success">Message sent! We will contact you soon.</div>}
      </form>
    </div>
  );
}


