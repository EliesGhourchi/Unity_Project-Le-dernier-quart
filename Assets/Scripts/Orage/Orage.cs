using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Orage : MonoBehaviour
{
    [SerializeField] private float delaiMin =8.0f;
    [SerializeField] private float delaiMax =20.0f;

    [SerializeField] private Light lumiere;
    [SerializeField] private GameObject eclair;
    [SerializeField] private Transform[] pointsImpact;
    [SerializeField] private float intensiteFlash = 8000.0f;
    [SerializeField] private int nbrFlashMax =4;
    [SerializeField] private int nbrFlashMin =1;

    [SerializeField] private float tempsMinFlash =0.05f;
    [SerializeField] private float tempsMaxFlash =0.3f;
    [SerializeField] private float tempsMinNoir =0.1f;
    [SerializeField] private float tempsMaxNoir =0.5f;


//orage
    [SerializeField] private AudioSource tonnerre;
    [SerializeField] private AudioClip[] sonsTonnerre;
    [SerializeField] private float vitesseSon = 100;


    private IEnumerator JouerTonnerre(Vector3 impact)
    {
        tonnerre.transform.position=impact;
        float distance = Vector3.Distance(Camera.main.transform.position, impact);
        yield return new WaitForSeconds(distance/vitesseSon);
        tonnerre.PlayOneShot(sonsTonnerre[Random.Range(0,sonsTonnerre.Length)]);
    }
    private IEnumerator BoucleOrage()
    {
        while (true)
        {
            yield return new WaitForSeconds(Random.Range(delaiMin,delaiMax));
            Debug.Log("eclair");
            yield return StartCoroutine(flash());
        }

    }
    private IEnumerator flash()
    {
        
        int nbrFlash = Random.Range(nbrFlashMin,nbrFlashMax);
        int ptImpact = Random.Range(0,pointsImpact.Length);
        eclair.transform.position = pointsImpact[ptImpact].position;
        eclair.transform.rotation = Quaternion.Euler(0, Random.Range(0f, 360f), 0);
        StartCoroutine(JouerTonnerre(eclair.transform.position));
        for(int i =0;i<nbrFlash; i++)
        {
            float tempsFlash = Random.Range(tempsMinFlash,tempsMaxFlash);
            float tempsNoir = Random.Range(tempsMinNoir,tempsMaxNoir);
            
            lumiere.intensity=intensiteFlash;
            eclair.SetActive(true);
            yield return new WaitForSeconds(tempsFlash);
            lumiere.intensity=0.0f;
            eclair.SetActive(false);
            yield return new WaitForSeconds(tempsNoir);

        }
        
    }
    // Start is called before the first frame update
    void Start()
    {
        StartCoroutine(BoucleOrage());
        eclair.SetActive(false);
    }

    // Update is called once per frame

}
