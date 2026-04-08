import { pgTable, text, integer, boolean, timestamp, serial, uuid } from "drizzle-orm/pg-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod/v4";

export const medicationsTable = pgTable("medications", {
  id: serial("id").primaryKey(),
  userId: uuid("user_id").notNull(),
  name: text("name").notNull(),
  dose: text("dose").notNull(),
  frequency: text("frequency").notNull(),
  scheduleTime: text("schedule_time"),
  takenToday: boolean("taken_today").notNull().default(false),
  takenCount: integer("taken_count").notNull().default(0),
  totalCount: integer("total_count").notNull().default(1),
  timestamp: timestamp("timestamp").notNull().defaultNow(),
});

export const insertMedicationSchema = createInsertSchema(medicationsTable).omit({ id: true, timestamp: true });
export type InsertMedication = z.infer<typeof insertMedicationSchema>;
export type Medication = typeof medicationsTable.$inferSelect;
