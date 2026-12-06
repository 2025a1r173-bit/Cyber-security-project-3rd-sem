"""Builds a SMALL synthetic demo dataset. Replace data/dataset.csv with a real public dataset
(Kaggle 'Phishing Email Dataset', SpamAssassin, Enron) for real accuracy numbers."""
import random, csv
random.seed(7)
B = ["PayPal", "Google", "Amazon", "Microsoft", "Apple", "SBI", "HDFC Bank", "Netflix"]
PH = ["Dear customer, your {b} account will be suspended within 24 hours. Verify your password immediately at http://{b2}-secure-login.com",
      "URGENT: unusual sign in detected on your {b} account. Confirm your login and OTP now or the account will be locked.",
      "{b} final notice: update your account and card number to avoid deactivation. Click http://{b2}.verify-now.net/login",
      "Your {b} payment failed. Log in to confirm your bank account details within 24 hours.",
      "Security alert from {b}! Your account needs verification. Enter your password and PIN at http://192.168.4.{n}/{b2}"]
SP = ["Congratulations! You are the lucky winner of a free gift worth $1000. Click here to claim your prize now!!!",
      "Buy now and get 70% discount on cheap watches. Limited time offer, unsubscribe anytime.",
      "Earn money working from home, 100% free registration. Join today!",
      "WINNER! Lottery prize waiting for you. Reply with your name to claim. Free gift included!!!",
      "Exclusive deal: cheap meds and big discount. Buy now before stock ends."]
LG = ["Hi team, please find attached the minutes of today's meeting. Let me know if I missed anything.",
      "Hey, are we still on for lunch tomorrow? I can book the table for 1 pm.",
      "Your order #{n} has shipped and will arrive on Friday. Track it from your account on our website.",
      "Reminder: project review is scheduled for Monday 10am in Room {n}. Please bring your reports.",
      "Thanks for your application. Our team will review it and get back to you next week.",
      "Hi Sarthak, the assignment deadline is extended to next Wednesday. Regards, Prof. Sharma"]
rows = []
for _ in range(120):
    n, b = random.randint(2, 250), random.choice(B)
    rows.append((random.choice(PH).format(b=b, b2=b.lower().replace(" ", ""), n=n), "phishing"))
    rows.append((random.choice(SP), "spam"))
    rows.append((random.choice(LG).format(n=n), "legitimate"))
with open("data/dataset.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["text", "label"]); w.writerows(rows)
print(len(rows), "rows written")
