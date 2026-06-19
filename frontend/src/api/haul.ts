import client from './client';
import type { HaulResult } from '../types/types';

export function buildHaul(budget: number): Promise<HaulResult> {
  return client.post('/haul/', { budget }).then((r) => r.data);
}
