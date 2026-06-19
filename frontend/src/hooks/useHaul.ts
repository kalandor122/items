import { useMutation } from '@tanstack/react-query';
import { buildHaul } from '../api/haul';
import type { HaulResult } from '../types/types';

export function useHaulBuilder() {
  return useMutation<HaulResult, Error, number>({
    mutationFn: (budget: number) => buildHaul(budget),
  });
}
