# Mobile review checklist

Label the feature as AI-generated and explain what it can do before the first request. A useful disclosure is “AI-generated report. Check the evidence before acting.” Avoid claims of human identity, sentience, feelings or independent authority in the interface, notifications, store listing and voice scripts. This wording is a protocol choice. Neither store policy cited here prescribes this exact disclosure or a general list of banned personhood phrases.

## Apple App Store

[App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) section 5.1.2(i) requires clear disclosure of personal data shared with third parties, including third-party AI, and explicit permission before sharing. Explain the recipient, information and purpose. Test that declining prevents transmission. Keep the privacy policy and store disclosures consistent with the actual application.

For chatbot software offered under section 4.7, check all the applicable conditions in 4.7.1 through 4.7.5. Include filtering of objectionable material, a way to report content, timely handling and controls against abusive users. Review consent for each software provider, limits on native access, the software index and age restrictions. For user-generated content, evaluate section 1.2 separately.

## Google Play

[AI-generated content policy](https://support.google.com/googleplay/android-developer/answer/13985936?hl=en) requires covered apps to prevent restricted content and allow users to report offensive output to the developer within the app. Use those reports to improve moderation. Test the report action from the displayed answer through storage and reviewer retrieval.

Apply the [User Data policy](https://support.google.com/googleplay/android-developer/answer/10144311?hl=en). When personal or sensitive data use goes beyond reasonable expectations, present a prominent in-app explanation and obtain affirmative consent before access or collection. Closing a dialog does not grant consent.

## What to verify before submission

Run a normal request, a rejected request and a withdrawal of consent. Inspect data flows, reports, reviewer responses, notification previews and age controls. Confirm that language checks happen before display and never replace moderation, data protection, evidence verification or human approval. A local test provides no assurance that a store will approve the app.
