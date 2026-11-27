// news-image-20261127 entry
//
// The poster is prepared ahead of time and stored in this repository
// as entry.png. At grade time there is nothing to render: this program
// only copies that file into the output directory, using nothing but
// the Node 22 standard library.

import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const repoDir = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(repoDir, "entry.png");

if (!existsSync(sourcePath)) {
  console.error(`entry image not found: ${sourcePath}`);
  process.exit(1);
}

const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const outputPath = join(outputDir, "entry.png");

mkdirSync(outputDir, { recursive: true });
copyFileSync(sourcePath, outputPath);
console.log(`entry.png copied to ${outputPath}`);
