# Demo script and viva questions

## Before the demo

- Open https://used-car-price-pk.onrender.com about 5 minutes early. The free server sleeps, and the first request can
  take up to a minute.
- Click through every page once.
- Backup: run the app on a laptop (see README) and keep the screenshots in `docs/figures/d3/` ready.

## Who presents what

| Part | Slides | Presenter |
|---|---|---|
| Problem, difficulty, data sources | 1 to 4 | M. Ahmed Nadeem (F2024065350) |
| Cleaning | 5 | M. Nouman Altaf (F2024065322) |
| EDA | 6 | Rana Abdullah (F2024065244) |
| Features, models, tuning, results | 7 to 10 | M. Nouman Altaf (F2024065322) |
| Architecture | 11 | M. Ahmed Nadeem (F2024065350) |
| Live demo, limitations | 12 and 13 | Rana Abdullah (F2024065244) |
| Conclusion | 14 | M. Ahmed Nadeem (F2024065350) |

## Live demo (5 minutes)

**1. Home (30 seconds).** Point to the three features and the key numbers.
Say: "The app learned from 288 real ads. Its average error is about 10 lakh, and we show that openly."

**2. Price Estimator, a common car (1 minute).** Enter:

| Field | Value |
|---|---|
| Country | Pakistan |
| City | Karachi |
| Make, Model | Toyota, Corolla |
| Year | 2018 |
| Mileage | 90,000 |
| Fuel type, Transmission | Petrol, Automatic |
| Engine size | leave empty |
| Colour | White |

Click **Estimate price**. Expected: about **42.8 lakh**, confidence **Medium**.
Say: "Engine size is optional. The model fills it in from similar cars and the app tells us so."

**3. Invalid input (45 seconds).** Change Year to `2050`, Mileage to `-5` and Engine size to `abc`. Click the button.
Expected: three red messages and no crash.
Say: "The browser checks the form first. The backend checks everything again, because someone can call the API without
our website."

**4. A rare car (45 seconds).** Choose BMW and X7, Year `2021`, Mileage `60000`, and empty the Engine size.
Expected: about **315 lakh**, confidence **Very low**, and three warnings.
Say: "We have only one ad for this car. The app does not hide that."

**5. Depreciation (45 seconds).** Enter the Corolla from step 2 again. Expected: about **25% lost in 5 years**.
Say: "Each year we add one year of age and 15,000 km. This is not a market forecast."

**6. Market Insights (45 seconds).** Show price and car age, then the tuning chart. Open "Show the numbers" once.
Say: "Older cars are cheaper, and tuning lowered the error of every model."

**7. About (30 seconds).** Show the limitations list.
Say: "These are asking prices from a small dataset, so this is a first guide and not a final price."

## 15 likely viva questions

**1. Where does your data come from?**
Motors.pk (239 Pakistani ads) and CarSwitch (49 UAE ads). We collected them ourselves in December 2026.

**2. Why not PakWheels or OLX?**
PakWheels' terms forbid automated access, and OLX refused our scraper with HTTP 401.

**3. Why only 288 ads and not 2,500?**
The large sites do not allow scraping, Motors.pk is small, and CarSwitch stopped answering us. We did not invent data.

**4. What is robots.txt, and is it enough?**
It tells programs which pages they may open. It is not enough: we also have to follow the Terms of Service.

**5. How did you clean the data?**
We changed price text to numbers, converted AED to PKR, used the middle of mileage ranges, fixed spellings, and removed
2 repeated cars and 36 ads without basic facts.

**6. Which models did you compare, and why Ridge?**
Ridge, KNN, Random Forest and XGBoost, with a Dummy as reference. Ridge had the lowest cross-validation MAE after
tuning (12.2 lakh) and is the easiest to explain. XGBoost was close (12.6).

**7. Why is MAE your main metric?**
It is the average error in rupees, so everyone understands it. RMSE punishes big mistakes more, R² shows how much of the
price differences we explain, and MAPE is the error in percent.

**8. What is data leakage, and how did you prevent it?**
Leakage means an input gives away the answer. We removed the other price columns, split the data first, and kept all
preparation inside one pipeline.

**9. Why did you train on log(price)?**
A few cars are very expensive. With the log, a 10% mistake counts the same for a cheap and an expensive car.

**10. When should we not trust a prediction?**
For rare models, luxury and imported cars, UAE cars, very old cars, very high mileage, and cities or colours with few
ads. The app shows a warning.

**11. Why is the same car more expensive in Lahore than in Karachi?**
The model learned a large city effect (about 29%) from few ads. The cars in the two cities are different, so a part of
this is not a real city effect. More data would fix it.

**12. How do you calculate the price range?**
The estimate plus or minus the test MAE. It is simple, but it is not a guarantee: it is too narrow for expensive cars
and too wide for cheap ones.

**13. What does the backend do?**
FastAPI loads the saved model once. Pydantic checks every input. Then the backend builds the features, asks the model
for a price and adds warnings.

**14. What happens with wrong or missing input?**
The frontend shows a message beside the field. The API returns HTTP 422 with one message for each wrong field. An
unexpected error returns HTTP 500 with a simple message, and the details go to the log.

**15. How does the frontend talk to the backend?**
React sends JSON with Axios to the address in `VITE_API_URL`. CORS allows only our own website to call the API from a
browser.
