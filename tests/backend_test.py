from my_package.Backend import Utils  # type: ignore
import my_package.vars as vars  # type: ignore

# data lives in vars.session_temp during a session and is only written to the json
# file on exit, so the tests check the session dictionary (and never touch the file)
TEST_EMAIL = "pytest_user"


def cleanup():
    vars.session_temp['emails'].pop(TEST_EMAIL, None)
    vars.session_temp['workoutData'].pop(TEST_EMAIL, None)


@Utils.time_func
def test_login():
    cleanup()
    try:
        # Test creating an account (Pass)
        assert Utils.createAcc(TEST_EMAIL, "test2")
        assert vars.session_temp['emails'][TEST_EMAIL] == "test2"
        assert vars.session_temp['workoutData'][TEST_EMAIL] == []

        # Test creating the same account again (Fail - would wipe their workouts)
        assert not Utils.createAcc(TEST_EMAIL, "other")
        assert vars.session_temp['emails'][TEST_EMAIL] == "test2"

        # Test creating an account with empty password (Fail)
        assert not Utils.createAcc("someone_new", "")

        # Test creating an account with empty email (Fail)
        assert not Utils.createAcc("", "test2")

        # Test email not found (Fail)
        assert not Utils.getInfo("nonexistent", "test2")

        # Test wrong password (Fail)
        assert not Utils.getInfo(TEST_EMAIL, "wrongpassword")

        # Test correct login (Pass)
        assert Utils.getInfo(TEST_EMAIL, "test2")
    finally:
        cleanup()


@Utils.time_func
def test_workout_tracking():
    cleanup()
    Utils.createAcc(TEST_EMAIL, "test2")
    vars.email = TEST_EMAIL
    try:
        # Test adding a workout (Pass)
        workout = ["Chest", "Bench Press", 10, 3, 100]
        assert Utils.addWorkout(workout)
        assert workout in vars.session_temp['workoutData'][TEST_EMAIL]

        # Test adding an invalid workout (Fail)
        assert not Utils.addWorkout(["Chest", "Select Workout", 0, 0, 0])
        assert not Utils.addWorkout(["Chest", "Bench Press", 10, 0, 100])
        assert not Utils.addWorkout(["Chest", "Bench Press", "ten", 3, 100])

        # Test adding two workouts and testing size (Pass)
        assert Utils.addWorkout(["Arms", "Bicep Curls", 30, 4, 50])
        assert Utils.addWorkout(["Legs", "Squats", 20, 5, 150])
        assert len(Utils.getWorkouts()) == 3

        # Test weekly total: 10*3*100 + 30*4*50 + 20*5*150
        assert Utils.getWeeklyStats() == (24000, 3)
        assert "24,000" in Utils.getRecentWeight()

        # Test deleting a workout
        assert Utils.deleteWorkout(0)
        assert len(Utils.getWorkouts()) == 2
        assert not Utils.deleteWorkout(10)

        # Test clearing history
        Utils.clearHistory()
        assert Utils.getWorkouts() == []
    finally:
        cleanup()
        vars.email = ""


@Utils.time_func
def test_account_settings():
    cleanup()
    Utils.createAcc(TEST_EMAIL, "old")
    vars.email = TEST_EMAIL
    try:
        assert not Utils.changePassword("wrong", "new")
        assert not Utils.changePassword("old", "")
        assert Utils.changePassword("old", "new")
        assert Utils.getInfo(TEST_EMAIL, "new")

        Utils.deleteAccount()
        assert not Utils.accountExists(TEST_EMAIL)
    finally:
        cleanup()
        vars.email = ""
