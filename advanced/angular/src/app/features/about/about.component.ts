import { Component } from '@angular/core';

@Component({
  standalone: true,
  selector: 'app-about',
  template: `
  <div class="container py-4">
    <h2>About</h2>
    <p>Demo app for comparing SSR and CSR performance across frameworks.</p>
  </div>
  `,
})
export class AboutComponent {}


