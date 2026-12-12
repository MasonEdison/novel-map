import { worlds } from '../content/registry';
import s from './WorldSwitch.module.css';

interface Props {
  currentId: string;
  onSwitch: (id: string) => void;
}

export function WorldSwitch({ currentId, onSwitch }: Props) {
  return (
    <label className={s.wrap} title="切换世界观">
      <span className={s.caption}>世界观</span>
      <select
        className={s.select}
        value={currentId}
        onChange={(e) => onSwitch(e.target.value)}
        aria-label="切换世界观"
      >
        {worlds.map((w) => (
          <option key={w.id} value={w.id}>
            {w.world.name}
          </option>
        ))}
      </select>
    </label>
  );
}
