import { pgTable, text, integer, boolean, timestamp, uuid } from "drizzle-orm/pg-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod/v4";

export const usersTable = pgTable("users", {
  id: uuid("id").primaryKey().defaultRandom(),
  email: text("email").notNull().unique(),
  passwordHash: text("password_hash").notNull(),
  name: text("name").notNull(),
  role: text("role").notNull().default("patient"),
  age: integer("age"),
  gender: text("gender"),
  conditions: text("conditions"),
  specialization: text("specialization"),
  points: integer("points").notNull().default(0),
  streak: integer("streak").notNull().default(0),
  theme: text("theme").notNull().default("light"),
  shareVitals: boolean("share_vitals").notNull().default(true),
  shareSymptoms: boolean("share_symptoms").notNull().default(true),
  shareMood: boolean("share_mood").notNull().default(true),
  shareMedications: boolean("share_medications").notNull().default(true),
  doctorId: uuid("doctor_id"),
  lastActiveAt: timestamp("last_active_at"),
  createdAt: timestamp("created_at").notNull().defaultNow(),
});

export const insertUserSchema = createInsertSchema(usersTable).omit({ id: true, createdAt: true });
export type InsertUser = z.infer<typeof insertUserSchema>;
export type User = typeof usersTable.$inferSelect;
