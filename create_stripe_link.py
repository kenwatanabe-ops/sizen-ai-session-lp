#!/usr/bin/env python3
"""
SIZEN Claude Code導入セッション — Stripe Payment Link 作成スクリプト
使い方:
  export STRIPE_SECRET_KEY=sk_test_xxxx  # テストモードのSecret Key
  python3 create_stripe_link.py [--line-url "https://line.me/ti/g2/xxxx"]

実行後、payment_link_url.txt にPayment Link URLが出力されます。
LP (index.html) 内の STRIPE_PAYMENT_LINK_PLACEHOLDER を自動で差し替えます。
"""

import sys
import os
import re
import json
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--line-url', default='LINE_OPENCHAT_URL_PLACEHOLDER',
                        help='LINEオープンチャットURL（決済完了後リダイレクト先）')
    parser.add_argument('--test', action='store_true', help='テストモード強制')
    args = parser.parse_args()

    api_key = os.environ.get('STRIPE_SECRET_KEY') or os.environ.get('STRIPE_API_KEY')
    if not api_key:
        print("ERROR: STRIPE_SECRET_KEY 環境変数が未設定です")
        print("  export STRIPE_SECRET_KEY=sk_test_xxxx")
        sys.exit(1)

    if not (api_key.startswith('sk_test_') or args.test):
        print("WARNING: テストキーを使用してください (sk_test_...)")
        print("  本番キー(sk_live_...)は使用しないでください")
        sys.exit(1)

    import stripe
    stripe.api_key = api_key

    print("Stripeに接続中...")

    # Product作成
    product = stripe.Product.create(
        name="Claude Code導入セッション（体験コース）",
        description="90分・個別Zoom / AIエージェントを自分で作れるようになる体験セッション",
    )
    print(f"✓ Product作成: {product.id}")

    # Price作成（5000円・税込・JPY）
    price = stripe.Price.create(
        product=product.id,
        unit_amount=5000,
        currency='jpy',
    )
    print(f"✓ Price作成: {price.id} (¥5,000 JPY)")

    # Payment Link作成
    link_params = {
        'line_items': [{'price': price.id, 'quantity': 1}],
        'billing_address_collection': 'auto',
        'phone_number_collection': {'enabled': False},
    }

    # 決済完了後のリダイレクト設定
    if args.line_url and 'PLACEHOLDER' not in args.line_url:
        link_params['after_completion'] = {
            'type': 'redirect',
            'redirect': {'url': args.line_url}
        }
        print(f"✓ 決済後リダイレクト: {args.line_url}")

    payment_link = stripe.PaymentLink.create(**link_params)
    url = payment_link.url
    print(f"✓ Payment Link作成: {url}")

    # URLをファイルに保存
    script_dir = os.path.dirname(os.path.abspath(__file__))
    url_file = os.path.join(script_dir, 'payment_link_url.txt')
    with open(url_file, 'w') as f:
        f.write(url)
    print(f"✓ URL保存: {url_file}")

    # index.html 内のプレースホルダーを差し替え
    html_path = os.path.join(script_dir, 'index.html')
    if os.path.exists(html_path):
        with open(html_path, 'r', encoding='utf-8') as f:
            html = f.read()

        # Stripeリンク差し替え
        updated = html.replace('STRIPE_PAYMENT_LINK_PLACEHOLDER', url)

        # LINEオープンチャットURL差し替え
        if args.line_url and 'PLACEHOLDER' not in args.line_url:
            updated = updated.replace('LINE_OPENCHAT_URL_PLACEHOLDER', args.line_url)

        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(updated)
        print(f"✓ index.html 更新: Stripeリンク差し込み完了")

    print("\n========================================")
    print(f"Payment Link URL: {url}")
    print("========================================")
    print("\n次のステップ:")
    print("1. index.html を GitHub にpush")
    print("   cd projects/sizen-coaching-lp && git add index.html && git commit -m 'feat: Stripe Payment Link設定' && git push")
    print("2. GitHub Pages (https://kenwatanabe-ops.github.io/sizen-ai-session-lp/) でテスト決済")
    print("   テストカード: 4242 4242 4242 4242 / 任意の有効期限・CVV")

if __name__ == '__main__':
    main()
