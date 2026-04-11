import processing.sound.*;

SoundFile click;
SoundFile narration;

PImage bg;
PImage icon;
PImage unclicked;
PImage clicked;
PImage settingU;
PImage settingC;


int titleHeight, titleWidth;
int titleX, titleY;
int buttonHeight, buttonWidth;
int buttonX, buttonY;
int settingX, settingY;
int panelWidth, panelHeight, panelX, panelY;
int toggleX, toggleY, toggleW, toggleH;

int state = 0;
boolean released = false;
boolean settingsOpen = false;
boolean soundOn = true;
int releaseTime = 0;
float fadeAlpha = 0;

void setup() {
  click = new SoundFile(this, "click_sound.mp3");
  narration = new SoundFile(this, "ElevenLabs_Bitcamp.mp3");
  fullScreen();
  pixelDensity(1);
  bg = loadImage("login.jpg");
  bg.resize(displayWidth, displayHeight);

  buttonWidth = displayWidth / 6;
  buttonHeight = displayHeight / 8;

  settingU = loadImage("settings_unclicked.png");
  settingC = loadImage("settings_clicked.png");

  settingU.resize(buttonWidth, buttonHeight);
  settingC.resize(buttonWidth, buttonHeight);

  settingX = displayWidth / 2 - buttonWidth / 2;
  settingY = displayHeight / 2 - buttonHeight / 2 + 35;  // more gap below center

  unclicked = loadImage("Start Unclicked1.png");
  clicked = loadImage("start clicked1.png");

  unclicked.resize(buttonWidth, buttonHeight);
  clicked.resize(buttonWidth, buttonHeight);

  buttonX = displayWidth / 2 - buttonWidth / 2;
  buttonY = displayHeight / 2 - buttonHeight / 2 - 100;  // more gap above center

  titleWidth = displayWidth / 2;
  titleHeight = displayHeight / 6;

  icon = loadImage("Title1.png");
  icon.resize(titleWidth, titleHeight);

  titleX = displayWidth / 2 - titleWidth / 2;
  titleY = displayHeight / 2 - titleHeight / 2 - 250;

  panelWidth = displayWidth / 2;
  panelHeight = displayHeight / 2;
  panelX = displayWidth / 2 - panelWidth / 2;
  panelY = displayHeight / 2 - panelHeight / 2;

  toggleW = 80;
  toggleH = 40;
  toggleX = panelX + 30;
  toggleY = panelY + 100;
}

boolean isHoveredButton() {
  return mouseX > buttonX && mouseX < buttonX + buttonWidth &&
         mouseY > buttonY && mouseY < buttonY + buttonHeight;
}

boolean isHoveredSetting() {
  return mouseX > settingX && mouseX < settingX + buttonWidth &&
         mouseY > settingY && mouseY < settingY + buttonHeight;
}

boolean isHoveredClose() {
  return mouseX > panelX + panelWidth - 40 && mouseX < panelX + panelWidth &&
         mouseY > panelY && mouseY < panelY + 40;
}


void mouseReleased() {
  if (settingsOpen) {
    if (isHoveredClose()) {
      if (soundOn)
        click.play();
      settingsOpen = false;  // close panel
    }
    // inside the if (settingsOpen) block, before the return:
    boolean overToggle = mouseX > panelX + 150 && mouseX < panelX + 150 + toggleW &&
                        mouseY > toggleY && mouseY < toggleY + toggleH;

    if (overToggle) {
      soundOn = !soundOn;  // flip the toggle
    }
    return;  // don't trigger other buttons while settings is open
  }

  if (isHoveredButton()) {
    if (soundOn)
      click.play();
    released = true;
    releaseTime = millis();
  }

  if (isHoveredSetting()) {
    if (soundOn)
      click.play();
    settingsOpen = true;
  }
}

void draw() {
  if (state == 0) {
    drawLoginScreen();
  } else if (state == 1) {
    drawNextLevel();
  }
}

void drawLoginScreen() {
  image(bg, 0, 0);
  image(icon, titleX, titleY);

  if (mousePressed && isHoveredButton()) {
    image(clicked, buttonX, buttonY);
  } else {
    image(unclicked, buttonX, buttonY);
  }

  if (mousePressed && isHoveredSetting()) {
    image(settingC, settingX, settingY);
  } else {
    image(settingU, settingX, settingY);
  }

  // after 500ms, fade to black then switch
  if (released && millis() - releaseTime > 500) {
    fadeAlpha = min(fadeAlpha + 5, 255);
    fill(0, fadeAlpha);
    noStroke();
    rect(0, 0, displayWidth, displayHeight);

    if (fadeAlpha >= 255) {
      if (soundOn)
        narration.play();
      state = 1;
      fadeAlpha = 0;
    }
  }
  if (settingsOpen) {
    drawSettingsPanel();
  }
}

void drawSettingsPanel() {
  // dim the background
  fill(0, 150);
  noStroke();
  rect(0, 0, displayWidth, displayHeight);

  // panel background
  fill(30, 30, 30);
  stroke(200);
  strokeWeight(2);
  rect(panelX, panelY, panelWidth, panelHeight, 10);  // 10 = rounded corners

  // title
  fill(255);
  textSize(36);
  textAlign(CENTER, TOP);
  text("Settings", displayWidth / 2, panelY + 20);

  // close button
  fill(180, 40, 40);
  noStroke();
  rect(panelX + panelWidth - 40, panelY, 40, 40, 5);
  fill(255);
  textSize(24);
  textAlign(CENTER, CENTER);
  text("X", panelX + panelWidth - 20, panelY + 20);

  // placeholder settings content
  fill(200);
  textSize(20);
  textAlign(LEFT, TOP);
  // label
  fill(200);
  textSize(20);
  textAlign(LEFT, CENTER);
  text("Music:", panelX + 30, toggleY + toggleH / 2);

  // toggle background
  if (soundOn) {
    fill(70, 200, 70);   // green = on
  } else {
    fill(150, 50, 50);   // red = off
  }
  noStroke();
  rect(panelX + 150, toggleY, toggleW, toggleH, toggleH / 2);  // rounded

  // toggle circle
  if (soundOn) {
    fill(255);
    ellipse(panelX + 150 + toggleW - toggleH/2, toggleY + toggleH/2, toggleH - 8, toggleH - 8);
  } else {
    fill(255);
    ellipse(panelX + 150 + toggleH/2, toggleY + toggleH/2, toggleH - 8, toggleH - 8);
  }
}

void drawNextLevel() {
  background(0);
  fill(255);
  textSize(48);
  textAlign(CENTER, CENTER);
  text("Next Level!", displayWidth / 2, displayHeight / 2);
}