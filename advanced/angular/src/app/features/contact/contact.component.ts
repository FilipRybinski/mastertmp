import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

@Component({
  standalone: true,
  selector: 'app-contact',
  imports: [CommonModule, FormsModule],
  template: `
  <div class="container py-4">
    <h2>Contact us</h2>
    <form class="row g-3" (ngSubmit)="submit()" #f="ngForm" novalidate>
      <div class="col-md-6">
        <label class="form-label">Name</label>
        <input class="form-control" name="name" [(ngModel)]="model.name" required />
        <div class="text-danger" *ngIf="f.submitted && !model.name">Name is required.</div>
      </div>
      <div class="col-md-6">
        <label class="form-label">Email</label>
        <input class="form-control" name="email" [(ngModel)]="model.email" required email />
        <div class="text-danger" *ngIf="f.submitted && (!model.email || !isValidEmail(model.email))">Valid email is required.</div>
      </div>
      <div class="col-12">
        <label class="form-label">Subject</label>
        <input class="form-control" name="subject" [(ngModel)]="model.subject" required />
        <div class="text-danger" *ngIf="f.submitted && !model.subject">Subject is required.</div>
      </div>
      <div class="col-12">
        <label class="form-label">Message</label>
        <textarea class="form-control" name="message" rows="4" [(ngModel)]="model.message" required></textarea>
        <div class="text-danger" *ngIf="f.submitted && !model.message">Message is required.</div>
      </div>
      <div class="col-12">
        <button class="btn btn-primary" type="submit">Send</button>
      </div>
      <div class="alert alert-success" *ngIf="success">Message sent! We will contact you soon.</div>
    </form>
  </div>
  `,
})
export class ContactComponent {
  model = { name: '', email: '', subject: '', message: '' };
  success = false;

  isValidEmail(email: string) {
    return /\S+@\S+\.\S+/.test(email);
  }

  submit() {
    if (!this.model.name || !this.isValidEmail(this.model.email) || !this.model.subject || !this.model.message) {
      this.success = false;
      return;
    }
    this.success = true;
  }
}


