import { mergeApplicationConfig, ApplicationConfig } from '@angular/core';
import { HTTP_TRANSFER_CACHE_ORIGIN_MAP } from '@angular/common/http';
import { provideServerRendering } from '@angular/platform-server';
import { appConfig } from './app.config';

const serverConfig: ApplicationConfig = {
  providers: [
    provideServerRendering(),
    // Map server origin to client origin if they differ; here they are the same, but keep for clarity.
    { provide: HTTP_TRANSFER_CACHE_ORIGIN_MAP, useValue: { 'http://localhost:3001': 'http://localhost:3001' } },
  ]
};

export const config = mergeApplicationConfig(appConfig, serverConfig);
