/*
 * This file is a part of Telegram X
 * Copyright © 2014 (tgx-android@pm.me)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program. If not, see <https://www.gnu.org/licenses/>.
 *
 * File created on 20/02/2016 at 18:09
 */
package io.github.vomw.im.data;

import android.view.View;

import androidx.annotation.Nullable;

import io.github.vomw.im.loader.AvatarReceiver;
import io.github.vomw.im.loader.Receiver;
import io.github.vomw.im.telegram.TdlibAccentColor;
import io.github.vomw.im.telegram.TdlibUi;
import io.github.vomw.im.util.text.Text;
import io.github.vomw.im.util.text.TextPart;

public abstract class TGSource {
  protected TGMessage msg;
  protected boolean isReady;

  public TGSource (TGMessage msg) {
    this.msg = msg;
  }

  public abstract boolean open (View view, Text text, TextPart part,  @Nullable TdlibUi.UrlOpenParameters openParameters, Receiver receiver);
  public abstract void load ();
  public abstract String getAuthorName ();
  public abstract TdlibAccentColor getAuthorAccentColor ();
  public abstract void requestAvatar (AvatarReceiver receiver);
  public abstract void destroy ();

  public boolean isReady () {
    return isReady;
  }
}
