import { pgTable, text, integer, boolean, timestamp, serial, uuid } from "drizzle-orm/pg-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod/v4";

export const healthDataTable = pgTable("health_data", {
  id: serial("id").primaryKey(),
  userId: uuid("user_id").notNull(),
  heartRate: integer("heart_rate"),
  steps: integer("steps"),
  sleepMinutes: integer("sleep_minutes"),
  spo2: integer("spo2"),
  bloodPressureSystolic: integer("blood_pressure_systolic"),
  bloodPressureDiastolic: integer("blood_pressure_diastolic"),
  mood: integer("mood"),
  fromDevice: boolean("from_device").notNull().default(false),
  timestamp: timestamp("timestamp").notNull().defaultNow(),
});

export const insertHealthDataSchema = createInsertSchema(healthDataTable).omit({ id: true });
export type InsertHealthData = z.infer<typeof insertHealthDataSchema>;
export type HealthData = typeof healthDataTable.$inferSelect;
