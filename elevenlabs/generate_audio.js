#!/usr/bin/env node
const { readFileSync, writeFileSync, existsSync, mkdirSync, readdirSync } = require("fs");
const { join, basename, extname } = require("path");
const { ElevenLabsClient } = require("@elevenlabs/elevenlabs-js");

const VOICE_ID = "mBrSC05W3bF5MPTogCbG";
const MODEL_ID = "eleven_multilingual_v2";
const AUDIO_DIR = "./elevenlabs/processed/audio/2";
const CHUNKS_DIR = "./elevenlabs/processed/trufas_split";
const ENV_PATH = "./elevenlabs/.env.local";

function loadEnv() {
  try {
    if (existsSync(ENV_PATH)) {
      const envContent = readFileSync(ENV_PATH, "utf-8");
      const lines = envContent.split("\n");
      for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed && !trimmed.startsWith("#")) {
          const [key, ...valueParts] = trimmed.split("=");
          if (key && valueParts.length > 0) {
            const value = valueParts.join("=").replace(/^["']|["']$/g, "");
            process.env[key] = value;
          }
        }
      }
    }
  } catch (err) {
    console.error("Error loading env:", err.message);
  }
}

function getChunkFiles() {
  try {
    if (!existsSync(CHUNKS_DIR)) {
      console.error(`Error: Chunks directory not found: ${CHUNKS_DIR}`);
      process.exit(1);
    }
    const files = readdirSync(CHUNKS_DIR)
      .filter(f => f.startsWith("chunk_") && f.endsWith(".txt"))
      .map(f => join(CHUNKS_DIR, f));
    files.sort((a, b) => {
      const numA = parseInt(basename(a, ".txt").replace("chunk_", ""));
      const numB = parseInt(basename(b, ".txt").replace("chunk_", ""));
      return numA - numB;
    });
    // Better numeric sort
    files.sort((a, b) => {
      const aNum = parseInt(basename(a).match(/\d+/)?.[0] || "0");
      const bNum = parseInt(basename(b).match(/\d+/)?.[0] || "0");
      return aNum - bNum;
    });
    return files;
  } catch (err) {
    console.error("Error reading chunks:", err.message);
    process.exit(1);
  }
}

async function main() {
  loadEnv();
  
  const apiKey = process.env.ELEVENLABS_API_KEY;
  if (!apiKey) {
    console.error("Error: ELEVENLABS_API_KEY environment variable not set");
    console.error(`Create ${ENV_PATH} with ELEVENLABS_API_KEY='your_key_here'`);
    process.exit(1);
  }
  
  if (!existsSync(AUDIO_DIR)) {
    mkdirSync(AUDIO_DIR, { recursive: true });
  }
  
  const client = new ElevenLabsClient({ apiKey });
  const chunkFiles = getChunkFiles();
  
  console.log(`Found ${chunkFiles.length} chunks to process`);
  
  for (let i = 0; i < chunkFiles.length; i++) {
    const chunkFile = chunkFiles[i];
    const chunkName = basename(chunkFile, ".txt");
    const outputFile = join(AUDIO_DIR, `${chunkName}.mp3`);
    
    if (existsSync(outputFile)) {
      console.log(`Skipping ${chunkName} (already exists)`);
      continue;
    }
    
    console.log(`Processing ${chunkName} (${i + 1}/${chunkFiles.length})...`);
    
    try {
      const text = readFileSync(chunkFile, "utf-8");
      
      if (!text.trim()) {
        console.log(`  Skipping empty chunk ${chunkName}`);
        continue;
      }
      
      let previousText = undefined;
      let nextText = undefined;
      
      if (i > 0) {
        const prevFile = chunkFiles[i - 1];
        const prevText = readFileSync(prevFile, "utf-8");
        previousText = prevText.length > 200 ? prevText.slice(-200) : prevText;
      }
      
      if (i < chunkFiles.length - 1) {
        const nextFile = chunkFiles[i + 1];
        const nextTextContent = readFileSync(nextFile, "utf-8");
        nextText = nextTextContent.length > 200 ? nextTextContent.slice(0, 200) : nextTextContent;
      }
      
      const audio = await client.textToSpeech.convert(VOICE_ID, {
        text: text,
        modelId: MODEL_ID,
        outputFormat: "mp3_44100_128",
        voiceSettings: {
          similarityBoost: 0.8,
          stability: 0.8,
        },
        languageCode: "es",
        previousText: previousText,
        nextText: nextText,
      });
      
      const chunks = [];
      for await (const chunk of audio) {
        chunks.push(chunk);
      }
      
      writeFileSync(outputFile, Buffer.concat(chunks));
      console.log(`  ✓ Saved to ${outputFile}`);
    } catch (err) {
      console.error(`  ✗ Error processing ${chunkName}:`, err.message);
      continue;
    }
  }
}

main();
