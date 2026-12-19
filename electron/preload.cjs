"use strict";

const { contextBridge } = require("electron");

contextBridge.exposeInMainWorld(
  "spfcDesktop",
  Object.freeze({
    isDesktop: true,
    platform: process.platform,
    version: "9.5.0",
  })
);
