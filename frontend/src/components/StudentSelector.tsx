import styles from "./StudentSelector.module.css";
import type { StudentOut } from "../types";

interface Props {
  students: StudentOut[];
  selectedId: number | null;
  onChange: (id: number) => void;
}

export default function StudentSelector({
  students,
  selectedId,
  onChange,
}: Props) {
  const handleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const value = e.target.value;
    if (value) {
      onChange(Number(value));
    }
  };

  return (
    <div className={styles.wrapper}>
      <select
        className={styles.select}
        value={selectedId ?? ""}
        onChange={handleChange}
      >
        <option value="" disabled className={styles.placeholder}>
          请选择学生
        </option>
        {students.map((s) => (
          <option key={s.id} value={s.id}>
            {s.name}
          </option>
        ))}
      </select>
    </div>
  );
}
