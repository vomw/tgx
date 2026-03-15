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
 * File created on 10/06/2017
 */
package io.github.vomw.im.voip.gui;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.os.Bundle;
import android.text.InputType;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.view.inputmethod.InputMethodManager;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.drinkless.tdlib.TdApi;
import io.github.vomw.im.BaseActivity;
import io.github.vomw.im.Log;
import io.github.vomw.im.R;
import io.github.vomw.im.core.Lang;
import io.github.vomw.im.telegram.Tdlib;
import io.github.vomw.im.telegram.TdlibAccount;
import io.github.vomw.im.telegram.TdlibManager;
import io.github.vomw.im.theme.Theme;
import io.github.vomw.im.tool.Screen;
import io.github.vomw.im.tool.UI;
import io.github.vomw.im.widget.MaterialEditTextGroup;
import io.github.vomw.im.widget.NoScrollTextView;

public class VoIPFeedbackActivity extends Activity {
  @Override
  protected void onCreate (Bundle savedInstanceState) {
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED);
    super.onCreate(savedInstanceState);

    overridePendingTransition(0, 0);

    View bgView = new View(this);
    setContentView(bgView);

    LinearLayout ll = new LinearLayout(this);
    ll.setOrientation(LinearLayout.VERTICAL);
    ll.setGravity(Gravity.CENTER_HORIZONTAL);
    int pad = Screen.dp(16f);
    ll.setPadding(pad, pad, pad, pad);

    final int textColor = Theme.textAccentColor();

    TextView text = new NoScrollTextView(this);
    text.setTextSize(TypedValue.COMPLEX_UNIT_SP, 16);
    text.setTextColor(textColor);
    text.setGravity(Gravity.CENTER);
    text.setText(Lang.getString(R.string.VoipRateCallAlert));
    ll.addView(text);

    final BetterRatingView bar = new BetterRatingView(this);
    LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.CENTER_HORIZONTAL);
    params.topMargin = Screen.dp(16f);
    ll.addView(bar, params);

    int accountId = getIntent().getIntExtra("account_id", TdlibAccount.NO_ID);
    int callId = getIntent().getIntExtra("call_id", 0);
    Tdlib tdlib = TdlibManager.getTdlib(accountId); // FIXME: acquire reference?

    final MaterialEditTextGroup commentBox = new MaterialEditTextGroup(this, tdlib);
    commentBox.setHint(R.string.VoipFeedbackCommentHint);
    commentBox.setVisibility(View.GONE);
    commentBox.getEditText().setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES | InputType.TYPE_TEXT_FLAG_MULTI_LINE);

    params = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.CENTER_HORIZONTAL);
    params.topMargin = Screen.dp(16f);
    ll.addView(commentBox, params);

    AlertDialog alert = new AlertDialog.Builder(this, Theme.dialogTheme())
      .setTitle(Lang.getString(R.string.AppName))
      .setView(ll)
      .setPositiveButton(Lang.getOK(), (dialog, which) -> {
        int rating = bar.getRating();
        String comment = rating < 5 ? commentBox.getText().toString() : "";
        Log.i(Log.TAG_VOIP, "Submitting call feedback, call_id: %d, rating: %d, comment: %s", callId, rating, comment);
        tdlib.send(new TdApi.SendCallRating(callId, rating, comment, null), tdlib.typedOkHandler());
        finishDelayed();
      })
      .setNegativeButton(Lang.getString(R.string.Cancel), (dialog, which) -> {
        Log.i(Log.TAG_VOIP, "User denied to give feedback");
        finishDelayed();
      })
      .show();
    BaseActivity.modifyAlert(this, alert, null);
    alert.setCanceledOnTouchOutside(true);
    alert.setOnCancelListener(dialog -> finish());
    final View btn = alert.getButton(DialogInterface.BUTTON_POSITIVE);
    btn.setEnabled(false);
    bar.setOnRatingChangeListener(rating -> {
      btn.setEnabled(rating > 0);
      commentBox.setVisibility(rating < 5 && rating > 0 ? View.VISIBLE : View.GONE);
      if (commentBox.getVisibility() == View.GONE) {
        InputMethodManager manager = ((InputMethodManager) getSystemService(INPUT_METHOD_SERVICE));
        if (manager != null) {
          manager.hideSoftInputFromWindow(commentBox.getWindowToken(), 0);
        }
      }
    });
  }

  private void finishDelayed () {
    UI.post(() -> finish(), 500);
  }

  @Override
  public void finish() {
    super.finish();
    overridePendingTransition(0, 0);
  }
}
