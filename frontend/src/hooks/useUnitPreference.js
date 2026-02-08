import { useAuth } from './useAuth';

export function useUnitPreference() {
  const { user } = useAuth();
  const preference = user?.unit_preference || 'metric';

  const formatWeight = (kg) => {
    if (preference === 'imperial') {
      return `${(kg * 2.20462).toFixed(1)} lbs`;
    }
    return `${kg} kg`;
  };

  const formatHeight = (cm) => {
    if (preference === 'imperial') {
      const totalInches = cm * 0.393701;
      const feet = Math.floor(totalInches / 12);
      const inches = Math.round(totalInches % 12);
      return `${feet}'${inches}"`;
    }
    return `${cm} cm`;
  };

  return { preference, formatWeight, formatHeight };
}
